# skillsynergy_backend/recommender/content_based.py
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from skillsynergy_backend.api.models import Skill  # if your models.py is here


_tfidf = None
_cosine_sim = None
_indices = None
_skills_df = None


def build_model():
    global _tfidf, _cosine_sim, _indices, _skills_df

    skills_qs = Skill.objects.all().values(
        "id", "name", "description"
    )
    if not skills_qs:
        return

    _skills_df = pd.DataFrame(list(skills_qs))
    _skills_df["text"] = (
            _skills_df["name"].fillna("") + " " +
            _skills_df["description"].fillna("")
    )

    tfidf = TfidfVectorizer(stop_words="english")
    tfidf_matrix = tfidf.fit_transform(_skills_df["text"])

    cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)

    _tfidf = tfidf
    _cosine_sim = cosine_sim
    _indices = pd.Series(_skills_df.index, index=_skills_df["id"]).drop_duplicates()


def get_similar_skills(skill_id: int, top_n: int = 5):
    if _tfidf is None or _cosine_sim is None or _indices is None:
        build_model()
    if _indices is None or skill_id not in _indices:
        return []

    idx = _indices[skill_id]
    sim_scores = list(enumerate(_cosine_sim[idx]))
    # sort by similarity descending, skip self (index 0)
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1: top_n + 1]

    similar_indices = [i for i, _ in sim_scores]
    similar_scores = [float(s) for _, s in sim_scores]

    results = []
    for i, score in zip(similar_indices, similar_scores):
        row = _skills_df.iloc[i]
        results.append({
            "skill_id": int(row["id"]),
            "name": row["name"],
            "similarity": round(score * 100, 2),
        })
    return results

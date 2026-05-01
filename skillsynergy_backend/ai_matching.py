import os
from skillsynergy_backend.skills.models import UserSkill
from skillsynergy_backend.users.models import User

def find_matches(user, limit=10):
    # Without OpenAI key: skill-based matching
    learning = UserSkill.objects.filter(
        user=user, is_learning=True
    ).values_list('skill_id', flat=True)

    offering = UserSkill.objects.filter(
        user=user, is_offering=True
    ).values_list('skill_id', flat=True)

    # Find users who teach what you want to learn AND want to learn what you teach
    candidates = User.objects.filter(
        is_active=True,
        user_skills__skill__in=learning,
        user_skills__is_offering=True
    ).exclude(id=user.id).distinct()

    scored = []
    for c in candidates:
        c_offering = UserSkill.objects.filter(
            user=c, is_offering=True
        ).values_list('skill_id', flat=True)
        c_learning = UserSkill.objects.filter(
            user=c, is_learning=True
        ).values_list('skill_id', flat=True)

        teach_match = len(set(learning) & set(c_offering))
        learn_match = len(set(offering) & set(c_learning))
        score = (teach_match * 60) + (learn_match * 40)

        if score > 0:
            scored.append({
                'user_id': str(c.id),
                'username': c.username,
                'full_name': c.full_name,
                'score': min(score * 10, 100),
                'avatar': c.avatar.url if c.avatar else None,
                'rating': float(c.rating_average),
                'trust_score': c.trust_score,
                'location': c.location,
            })

    scored.sort(key=lambda x: x['score'], reverse=True)
    return scored[:limit]

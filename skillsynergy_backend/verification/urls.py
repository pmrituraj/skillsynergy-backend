from django.urls import path, include
from rest_framework.routers import DefaultRouter
from skillsynergy_backend.verification.views import (
    PortfolioProofViewSet, EndorsementViewSet, ChallengeViewSet,
    SkillChallengeSubmissionViewSet, ExpertReviewViewSet,
    UserSkillBadgeViewSet, VerificationRequestViewSet)

router = DefaultRouter()
router.register(r'portfolio', PortfolioProofViewSet, basename='portfolio')
router.register(r'endorsements', EndorsementViewSet, basename='endorsement')
router.register(r'challenges', ChallengeViewSet, basename='challenge')
router.register(r'submissions', SkillChallengeSubmissionViewSet, basename='submission')
router.register(r'expert-reviews', ExpertReviewViewSet, basename='expert-review')
router.register(r'badges', UserSkillBadgeViewSet, basename='badge')
router.register(r'requests', VerificationRequestViewSet, basename='verification-request')

urlpatterns = [path('', include(router.urls))]

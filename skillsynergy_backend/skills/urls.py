from django.urls import path, include
from rest_framework.routers import DefaultRouter
from skillsynergy_backend.skills.views import (
    SkillCategoryViewSet, SkillViewSet, UserSkillViewSet,
    SkillTagViewSet, SkillRecommendationViewSet)

router = DefaultRouter()
router.register(r'categories', SkillCategoryViewSet, basename='skill-category')
router.register(r'user-skills', UserSkillViewSet, basename='user-skill')
router.register(r'tags', SkillTagViewSet, basename='skill-tag')
router.register(r'recommendations', SkillRecommendationViewSet, basename='skill-recommendation')
router.register(r'', SkillViewSet, basename='skill')

urlpatterns = [path('', include(router.urls))]

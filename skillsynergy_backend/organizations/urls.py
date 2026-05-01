from django.urls import path, include
from rest_framework.routers import DefaultRouter
from skillsynergy_backend.organizations.views import (
    OrganizationViewSet, OrganizationMemberViewSet, OrganizationInviteViewSet,
    OrganizationSkillViewSet, OrganizationChallengeViewSet)

router = DefaultRouter()
router.register(r'members', OrganizationMemberViewSet, basename='org-member')
router.register(r'invites', OrganizationInviteViewSet, basename='org-invite')
router.register(r'skills', OrganizationSkillViewSet, basename='org-skill')
router.register(r'challenges', OrganizationChallengeViewSet, basename='org-challenge')
router.register(r'', OrganizationViewSet, basename='organization')

urlpatterns = [path('', include(router.urls))]

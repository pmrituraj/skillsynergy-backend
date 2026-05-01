from django.urls import path, include
from rest_framework.routers import DefaultRouter
from skillsynergy_backend.swaps.views import (
    SwapViewSet, SwapProofViewSet, SwapFeedbackViewSet,
    SwapScheduleViewSet, QuickHelpRequestViewSet, QuickHelpRatingViewSet)

router = DefaultRouter()
router.register(r'feedback', SwapFeedbackViewSet, basename='swap-feedback')
router.register(r'proofs', SwapProofViewSet, basename='swap-proof')
router.register(r'schedules', SwapScheduleViewSet, basename='swap-schedule')
router.register(r'quick-help', QuickHelpRequestViewSet, basename='quick-help')
router.register(r'quick-help-ratings', QuickHelpRatingViewSet, basename='quick-help-rating')
router.register(r'', SwapViewSet, basename='swap')

urlpatterns = [path('', include(router.urls))]

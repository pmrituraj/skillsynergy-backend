from django.urls import path, include
from rest_framework.routers import DefaultRouter
from skillsynergy_backend.messaging.views import (
    MessageThreadViewSet, MessageViewSet, NotificationViewSet, CalendarEventViewSet)

router = DefaultRouter()
router.register(r'threads', MessageThreadViewSet, basename='thread')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'calendar', CalendarEventViewSet, basename='calendar')
router.register(r'', MessageViewSet, basename='message')

urlpatterns = [path('', include(router.urls))]

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from skillsynergy_backend.messaging.models import MessageThread, Message, Notification, CalendarEvent
from skillsynergy_backend.messaging.serializers import (
    MessageThreadSerializer, MessageSerializer,
    NotificationSerializer, CalendarEventSerializer)

class MessageThreadViewSet(viewsets.ModelViewSet):
    serializer_class = MessageThreadSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MessageThread.objects.filter(participants=self.request.user)

    def perform_create(self, serializer):
        thread = serializer.save()
        thread.participants.add(self.request.user)

class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        thread_id = self.request.query_params.get('thread')
        if thread_id:
            return Message.objects.filter(thread_id=thread_id, is_deleted=False)
        return Message.objects.filter(sender=self.request.user, is_deleted=False)

    def perform_create(self, serializer):
        message = serializer.save(sender=self.request.user)
        thread = message.thread
        thread.last_message_at = timezone.now()
        thread.last_message_preview = message.content[:200]
        thread.save()

class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True, read_at=timezone.now())
        return Response({'status': 'all marked read'})

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.read_at = timezone.now()
        notif.save()
        return Response({'status': 'marked read'})

class CalendarEventViewSet(viewsets.ModelViewSet):
    serializer_class = CalendarEventSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CalendarEvent.objects.filter(user=self.request.user, is_cancelled=False)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

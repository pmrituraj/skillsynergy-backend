from django.contrib import admin
from skillsynergy_backend.messaging.models import MessageThread, Message, Notification, CalendarEvent

@admin.register(MessageThread)
class MessageThreadAdmin(admin.ModelAdmin):
    list_display = ['id', 'thread_type', 'last_message_at', 'is_archived']
    list_filter = ['thread_type', 'is_archived']

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'thread', 'message_type', 'is_read', 'created_at']
    list_filter = ['message_type', 'is_read']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'priority']

admin.site.register(CalendarEvent)

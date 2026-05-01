"""
Messaging models for SkillSynergy
"""
from django.db import models
from skillsynergy_backend.users.models import User
from skillsynergy_backend.swaps.models import Swap
import uuid


class MessageThread(models.Model):
    """
    Message conversation threads
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Participants
    participants = models.ManyToManyField(User, related_name='message_threads')
    
    # Thread type
    thread_type = models.CharField(
        max_length=20,
        choices=[
            ('direct', 'Direct Message'),
            ('swap', 'Swap Conversation'),
            ('group', 'Group Chat'),
        ],
        default='direct'
    )
    
    # Related swap (if applicable)
    swap = models.ForeignKey(
        Swap,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='message_threads'
    )
    
    # Thread info
    title = models.CharField(max_length=200, blank=True)
    
    # Last message tracking
    last_message_at = models.DateTimeField(null=True, blank=True)
    last_message_preview = models.CharField(max_length=200, blank=True)
    
    # Thread settings
    is_archived = models.BooleanField(default=False)
    is_muted = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-last_message_at', '-created_at']
        indexes = [
            models.Index(fields=['-last_message_at']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        participant_emails = ', '.join([p.email for p in self.participants.all()[:2]])
        return f"Thread: {participant_emails}"
    
    def get_other_participant(self, user):
        """Get the other participant in a direct message"""
        return self.participants.exclude(id=user.id).first()


class Message(models.Model):
    """
    Individual messages
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    thread = models.ForeignKey(
        MessageThread,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    
    # Message content
    content = models.TextField()
    message_type = models.CharField(
        max_length=20,
        choices=[
            ('text', 'Text'),
            ('image', 'Image'),
            ('file', 'File'),
            ('audio', 'Audio'),
            ('video', 'Video'),
            ('system', 'System Message'),
        ],
        default='text'
    )
    
    # Attachments
    attachment = models.FileField(upload_to='messages/attachments/', null=True, blank=True)
    attachment_url = models.URLField(blank=True)
    attachment_filename = models.CharField(max_length=255, blank=True)
    
    # Read status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Reactions
    reactions = models.JSONField(default=dict, blank=True)
    
    # Reply/threading
    reply_to = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies'
    )
    
    # Message status
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    # Edit tracking
    is_edited = models.BooleanField(default=False)
    edited_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['thread', 'created_at']),
            models.Index(fields=['sender', 'created_at']),
        ]
    
    def __str__(self):
        return f"Message from {self.sender.email} in {self.thread.id}"


class MessageReadStatus(models.Model):
    """
    Track read status per user per thread
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    thread = models.ForeignKey(
        MessageThread,
        on_delete=models.CASCADE,
        related_name='read_statuses'
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    last_read_message = models.ForeignKey(
        Message,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    last_read_at = models.DateTimeField(auto_now=True)
    unread_count = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['thread', 'user']
        indexes = [
            models.Index(fields=['user', 'unread_count']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.thread.id} - {self.unread_count} unread"


class Notification(models.Model):
    """
    User notifications
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    
    notification_type = models.CharField(
        max_length=30,
        choices=[
            ('swap_request', 'Swap Request'),
            ('swap_accepted', 'Swap Accepted'),
            ('swap_completed', 'Swap Completed'),
            ('message', 'New Message'),
            ('endorsement', 'New Endorsement'),
            ('badge_earned', 'Badge Earned'),
            ('verification_update', 'Verification Update'),
            ('quick_help_request', 'Quick Help Request'),
            ('quick_help_matched', 'Quick Help Matched'),
            ('rating_received', 'Rating Received'),
            ('connection_request', 'Connection Request'),
            ('challenge_available', 'New Challenge Available'),
            ('system', 'System Notification'),
        ]
    )
    
    title = models.CharField(max_length=200)
    message = models.TextField()
    
    # Related objects (store IDs as strings)
    related_object_type = models.CharField(max_length=50, blank=True)
    related_object_id = models.CharField(max_length=100, blank=True)
    
    # Action URL
    action_url = models.CharField(max_length=500, blank=True)
    
    # Status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Priority
    priority = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('normal', 'Normal'),
            ('high', 'High'),
            ('urgent', 'Urgent'),
        ],
        default='normal'
    )
    
    # Delivery channels
    sent_via_email = models.BooleanField(default=False)
    sent_via_push = models.BooleanField(default=False)
    sent_via_sms = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['notification_type']),
        ]
    
    def __str__(self):
        return f"Notification for {self.user.email}: {self.title}"


class CalendarEvent(models.Model):
    """
    Calendar events for scheduled swaps and sessions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='calendar_events')
    
    # Event details
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    timezone = models.CharField(max_length=50, default='UTC')
    
    # Event type
    event_type = models.CharField(
        max_length=20,
        choices=[
            ('swap', 'Skill Swap'),
            ('quick_help', 'Quick Help'),
            ('challenge', 'Challenge'),
            ('availability', 'Available Slot'),
            ('other', 'Other'),
        ],
        default='swap'
    )
    
    # Related objects
    swap = models.ForeignKey(
        Swap,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='calendar_events'
    )
    
    # Location
    location = models.CharField(max_length=500, blank=True)
    meeting_url = models.URLField(blank=True)
    
    # Reminders
    reminder_minutes_before = models.JSONField(
        default=list,
        blank=True,
        help_text="List of minutes before event to send reminders"
    )
    
    # Calendar sync
    external_calendar_id = models.CharField(max_length=200, blank=True)
    calendar_provider = models.CharField(
        max_length=20,
        choices=[
            ('google', 'Google'),
            ('apple', 'Apple'),
            ('outlook', 'Outlook'),
        ],
        blank=True
    )
    sync_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('synced', 'Synced'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    # Status
    is_cancelled = models.BooleanField(default=False)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['user', 'start_time']),
            models.Index(fields=['start_time', 'end_time']),
        ]
    
    def __str__(self):
        return f"Event: {self.title} for {self.user.email} at {self.start_time}"

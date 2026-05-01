"""
User models for SkillSynergy
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    # Location and timezone
    location = models.CharField(max_length=255, blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Privacy settings
    profile_visibility = models.CharField(
        max_length=20,
        choices=[
            ('public', 'Public'),
            ('connections', 'Connections Only'),
            ('private', 'Private'),
        ],
        default='public'
    )
    show_location = models.BooleanField(default=True)
    show_email = models.BooleanField(default=False)
    
    # Availability
    is_available_now = models.BooleanField(default=False)
    availability_status = models.CharField(
        max_length=20,
        choices=[
            ('online', 'Online'),
            ('offline', 'Offline'),
            ('away', 'Away'),
            ('busy', 'Busy'),
        ],
        default='offline'
    )
    
    # Stats
    total_swaps = models.IntegerField(default=0)
    completed_swaps = models.IntegerField(default=0)
    rating_average = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    rating_count = models.IntegerField(default=0)
    trust_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Verification
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    identity_verified = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_active = models.DateTimeField(auto_now=True)
    
    # Social links
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['created_at']),
            models.Index(fields=['rating_average']),
            models.Index(fields=['trust_score']),
        ]
    
    def __str__(self):
        return f"{self.email} - {self.full_name or self.username}"
    
    def update_rating(self, new_rating):
        """Update user's average rating"""
        total = (self.rating_average * self.rating_count) + new_rating
        self.rating_count += 1
        self.rating_average = total / self.rating_count
        self.save()
    
    def update_trust_score(self, delta):
        """Update user's trust score"""
        new_score = self.trust_score + delta
        self.trust_score = max(0, min(100, new_score))  # Clamp between 0-100
        self.save()


class UserSettings(models.Model):
    """
    User preferences and notification settings
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    
    # Specific notification types
    notify_swap_requests = models.BooleanField(default=True)
    notify_messages = models.BooleanField(default=True)
    notify_endorsements = models.BooleanField(default=True)
    notify_verification_updates = models.BooleanField(default=True)
    notify_quick_help_requests = models.BooleanField(default=True)
    
    # Privacy preferences
    allow_ai_matching = models.BooleanField(default=True)
    show_in_discovery = models.BooleanField(default=True)
    allow_anonymous_swaps = models.BooleanField(default=False)
    
    # Calendar integration
    calendar_sync_enabled = models.BooleanField(default=False)
    calendar_provider = models.CharField(
        max_length=20,
        choices=[
            ('google', 'Google Calendar'),
            ('apple', 'Apple Calendar'),
            ('outlook', 'Outlook Calendar'),
        ],
        blank=True
    )
    
    # Language and locale
    language = models.CharField(max_length=10, default='en')
    date_format = models.CharField(max_length=20, default='MM/DD/YYYY')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Settings for {self.user.email}"


class UserConnection(models.Model):
    """
    User connections/friendships
    """
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connections_made')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connections_received')
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('accepted', 'Accepted'),
            ('blocked', 'Blocked'),
        ],
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['from_user', 'to_user']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.from_user.email} -> {self.to_user.email} ({self.status})"


class UserAvailability(models.Model):
    """
    User availability schedule
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='availability_schedule')
    day_of_week = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(6)],
        help_text="0=Monday, 6=Sunday"
    )
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_available = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['day_of_week', 'start_time']
        unique_together = ['user', 'day_of_week', 'start_time']
    
    def __str__(self):
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        return f"{self.user.email} - {days[self.day_of_week]} {self.start_time}-{self.end_time}"

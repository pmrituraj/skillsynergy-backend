"""
Swap/Exchange models for SkillSynergy
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from skillsynergy_backend.users.models import User
from skillsynergy_backend.skills.models import Skill, UserSkill
import uuid


class Swap(models.Model):
    """
    Main swap/exchange model
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Participants
    initiator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='initiated_swaps'
    )
    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_swaps'
    )
    
    # Skills being swapped
    initiator_skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='swaps_as_offering',
        help_text="Skill initiator is teaching"
    )
    receiver_skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='swaps_as_learning',
        help_text="Skill receiver is teaching"
    )
    
    # Swap details
    status = models.CharField(
        max_length=20,
        choices=[
            ('requested', 'Requested'),
            ('accepted', 'Accepted'),
            ('scheduled', 'Scheduled'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
            ('disputed', 'Disputed'),
        ],
        default='requested'
    )
    
    # Session details
    scheduled_time = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.IntegerField(default=60)
    
    format = models.CharField(
        max_length=20,
        choices=[
            ('video', 'Video Call'),
            ('audio', 'Audio Call'),
            ('chat', 'Text Chat'),
            ('in_person', 'In Person'),
            ('async', 'Asynchronous'),
        ],
        default='video'
    )
    
    location_type = models.CharField(
        max_length=20,
        choices=[
            ('remote', 'Remote'),
            ('local', 'Local'),
            ('hybrid', 'Hybrid'),
        ],
        default='remote'
    )
    
    meeting_url = models.URLField(blank=True, help_text="Video call URL")
    physical_location = models.CharField(max_length=255, blank=True)
    
    # Description and notes
    initiator_note = models.TextField(blank=True, help_text="Message from initiator")
    receiver_note = models.TextField(blank=True, help_text="Message from receiver")
    admin_notes = models.TextField(blank=True, help_text="Internal admin notes")
    
    # Proof submission
    initiator_proof_submitted = models.BooleanField(default=False)
    receiver_proof_submitted = models.BooleanField(default=False)
    
    # Completion tracking
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancelled_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cancelled_swaps'
    )
    cancellation_reason = models.TextField(blank=True)
    
    # Quick session flag
    is_quick_session = models.BooleanField(
        default=False,
        help_text="Instant/quick help session"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['initiator', 'status']),
            models.Index(fields=['receiver', 'status']),
            models.Index(fields=['scheduled_time']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return (f"Swap: {self.initiator.email} ({self.initiator_skill.name}) "
                f"↔ {self.receiver.email} ({self.receiver_skill.name})")
    
    def get_participant(self, user):
        """Get the other participant in the swap"""
        if user == self.initiator:
            return self.receiver
        return self.initiator


class SwapProof(models.Model):
    """
    Proof/evidence of completed swap sessions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    swap = models.ForeignKey(Swap, on_delete=models.CASCADE, related_name='proofs')
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_proofs')
    
    proof_type = models.CharField(
        max_length=20,
        choices=[
            ('screenshot', 'Screenshot'),
            ('video', 'Video Recording'),
            ('document', 'Document'),
            ('photo', 'Photo'),
            ('testimonial', 'Written Testimonial'),
            ('link', 'External Link'),
        ],
        default='screenshot'
    )
    
    title = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    
    # File uploads
    file = models.FileField(upload_to='swap_proofs/', null=True, blank=True)
    external_url = models.URLField(blank=True)
    
    # Review status
    is_approved = models.BooleanField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_proofs'
    )
    review_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Proof for {self.swap.id} by {self.submitted_by.email}"


class SwapFeedback(models.Model):
    """
    Ratings and feedback after swap completion
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    swap = models.ForeignKey(Swap, on_delete=models.CASCADE, related_name='feedback')
    
    # Who is giving feedback
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='given_feedback'
    )
    # Who is receiving feedback
    reviewee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_feedback'
    )
    
    # Ratings (1-5)
    overall_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    teaching_quality = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    communication = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    punctuality = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    
    # Written feedback
    comment = models.TextField(blank=True)
    
    # Would recommend
    would_swap_again = models.BooleanField(default=True)
    
    # Visibility
    is_public = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['swap', 'reviewer', 'reviewee']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Feedback: {self.reviewer.email} → {self.reviewee.email} ({self.overall_rating}★)"


class SwapSchedule(models.Model):
    """
    Proposed time slots for swaps
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    swap = models.ForeignKey(Swap, on_delete=models.CASCADE, related_name='schedule_proposals')
    proposed_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    proposed_time = models.DateTimeField()
    duration_minutes = models.IntegerField(default=60)
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('proposed', 'Proposed'),
            ('accepted', 'Accepted'),
            ('rejected', 'Rejected'),
            ('expired', 'Expired'),
        ],
        default='proposed'
    )
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['proposed_time']
    
    def __str__(self):
        return f"Schedule proposal for {self.swap.id} at {self.proposed_time}"


class QuickHelpRequest(models.Model):
    """
    Instant/quick help requests
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    requester = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='help_requests'
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('open', 'Open'),
            ('matched', 'Matched'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='open'
    )
    
    # Matching
    helper = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='help_provided'
    )
    matched_at = models.DateTimeField(null=True, blank=True)
    
    # Session details
    session_url = models.URLField(blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Expiry
    expires_at = models.DateTimeField(help_text="Request auto-expires after this time")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'skill']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Quick Help: {self.title} - {self.requester.email}"


class QuickHelpRating(models.Model):
    """
    Ratings for quick help sessions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request = models.ForeignKey(
        QuickHelpRequest,
        on_delete=models.CASCADE,
        related_name='ratings'
    )
    
    # Who is rating
    rater = models.ForeignKey(User, on_delete=models.CASCADE, related_name='help_ratings_given')
    # Who is being rated
    rated_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='help_ratings_received')
    
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['request', 'rater', 'rated_user']
    
    def __str__(self):
        return f"Help Rating: {self.rater.email} → {self.rated_user.email} ({self.rating}★)"

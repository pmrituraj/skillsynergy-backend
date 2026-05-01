"""
Verification models for SkillSynergy
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from skillsynergy_backend.users.models import User
from skillsynergy_backend.skills.models import UserSkill, Skill
from skillsynergy_backend.swaps.models import Swap
import uuid


class PortfolioProof(models.Model):
    """
    Portfolio items as proof of skill
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_skill = models.ForeignKey(
        UserSkill,
        on_delete=models.CASCADE,
        related_name='portfolio_proofs'
    )
    swap = models.ForeignKey(
        Swap,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Optional: proof from a specific swap"
    )
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # File uploads
    file = models.FileField(upload_to='portfolio/', null=True, blank=True)
    image = models.ImageField(upload_to='portfolio/images/', null=True, blank=True)
    video_url = models.URLField(blank=True, help_text="YouTube, Vimeo, etc.")
    external_url = models.URLField(blank=True, help_text="GitHub, Behance, etc.")
    
    # Review/verification
    review_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Review'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
            ('flagged', 'Flagged'),
        ],
        default='pending'
    )
    
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_portfolios'
    )
    review_notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    # AI scan results
    ai_scan_completed = models.BooleanField(default=False)
    ai_scan_result = models.JSONField(null=True, blank=True)
    plagiarism_score = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )
    
    # Visibility
    is_public = models.BooleanField(default=True)
    
    # Stats
    view_count = models.IntegerField(default=0)
    like_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_skill', 'review_status']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Portfolio: {self.title} - {self.user_skill.user.email}"


class Endorsement(models.Model):
    """
    Peer endorsements for skills
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    endorsed_skill = models.ForeignKey(
        UserSkill,
        on_delete=models.CASCADE,
        related_name='endorsements'
    )
    endorser = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='endorsements_given'
    )
    swap = models.ForeignKey(
        Swap,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Optional: endorsement from a specific swap"
    )
    
    # Rating and feedback
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    testimonial = models.TextField(blank=True)
    
    # Specific skill aspects
    skill_depth = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        help_text="Depth of knowledge"
    )
    teaching_ability = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        help_text="Ability to teach/explain"
    )
    
    # Relationship strength (how well they know each other)
    relationship_strength = models.CharField(
        max_length=20,
        choices=[
            ('worked_with', 'Worked Together'),
            ('studied_with', 'Studied Together'),
            ('mentored', 'Mentor/Mentee'),
            ('colleague', 'Colleague'),
            ('swapped', 'Skill Swap'),
            ('other', 'Other'),
        ],
        default='swapped'
    )
    
    # Verification
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    # Visibility
    is_public = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['endorsed_skill', 'endorser']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['endorsed_skill', 'is_verified']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Endorsement: {self.endorser.email} → {self.endorsed_skill}"


class Challenge(models.Model):
    """
    Skill challenges/tests
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='challenges')
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    instructions = models.TextField()
    
    challenge_type = models.CharField(
        max_length=20,
        choices=[
            ('live', 'Live Performance'),
            ('recorded', 'Recorded Video'),
            ('quiz', 'Quiz/Test'),
            ('project', 'Project Submission'),
            ('code', 'Code Challenge'),
            ('creative', 'Creative Work'),
        ],
        default='project'
    )
    
    # Difficulty
    difficulty = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ],
        default='intermediate'
    )
    
    # Time limits
    time_limit_minutes = models.IntegerField(
        null=True,
        blank=True,
        help_text="Time limit for completion"
    )
    
    # Grading criteria
    grading_criteria = models.JSONField(
        null=True,
        blank=True,
        help_text="Structured grading rubric"
    )
    passing_score = models.IntegerField(
        default=70,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Resources
    resource_files = models.FileField(upload_to='challenges/resources/', null=True, blank=True)
    reference_urls = models.TextField(blank=True, help_text="URLs, one per line")
    
    # Created by
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_challenges'
    )
    
    # Stats
    total_attempts = models.IntegerField(default=0)
    total_passes = models.IntegerField(default=0)
    average_score = models.FloatField(default=0.0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['skill', 'is_active']),
            models.Index(fields=['difficulty']),
        ]
    
    def __str__(self):
        return f"Challenge: {self.title} ({self.skill.name})"


class SkillChallengeSubmission(models.Model):
    """
    User submissions for skill challenges
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_skill = models.ForeignKey(
        UserSkill,
        on_delete=models.CASCADE,
        related_name='challenge_submissions'
    )
    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name='submissions'
    )
    
    # Submission content
    submission_text = models.TextField(blank=True)
    submission_file = models.FileField(upload_to='challenges/submissions/', null=True, blank=True)
    submission_url = models.URLField(blank=True)
    
    # Timing
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    time_taken_minutes = models.IntegerField(null=True, blank=True)
    
    # Status and grading
    status = models.CharField(
        max_length=20,
        choices=[
            ('in_progress', 'In Progress'),
            ('submitted', 'Submitted'),
            ('under_review', 'Under Review'),
            ('graded', 'Graded'),
            ('passed', 'Passed'),
            ('failed', 'Failed'),
        ],
        default='in_progress'
    )
    
    score = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Review
    reviewer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_submissions'
    )
    reviewer_notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    # AI grading (if applicable)
    ai_graded = models.BooleanField(default=False)
    ai_score = models.IntegerField(null=True, blank=True)
    ai_feedback = models.TextField(blank=True)
    
    # Attempts
    attempt_number = models.IntegerField(default=1)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_skill', 'status']),
            models.Index(fields=['challenge', 'status']),
        ]
    
    def __str__(self):
        return f"Submission: {self.challenge.title} by {self.user_skill.user.email}"


class ExpertReview(models.Model):
    """
    Expert/professional reviews for skills
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_skill = models.ForeignKey(
        UserSkill,
        on_delete=models.CASCADE,
        related_name='expert_reviews'
    )
    expert = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='expert_reviews_given',
        help_text="User with expert status"
    )
    
    # Review content
    review_type = models.CharField(
        max_length=20,
        choices=[
            ('interview', 'Live Interview'),
            ('portfolio', 'Portfolio Review'),
            ('test', 'Expert Test'),
            ('certification', 'Certification Verification'),
        ],
        default='portfolio'
    )
    
    notes = models.TextField()
    strengths = models.TextField(blank=True)
    areas_for_improvement = models.TextField(blank=True)
    
    # Scoring
    score = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Recommendation
    recommended_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ]
    )
    
    approved = models.BooleanField(default=False)
    certification_url = models.URLField(blank=True, help_text="Link to certification if applicable")
    
    # Validity
    valid_until = models.DateField(null=True, blank=True, help_text="Expiry date for review")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_skill', 'approved']),
        ]
    
    def __str__(self):
        return f"Expert Review: {self.user_skill} by {self.expert.email}"


class UserSkillBadge(models.Model):
    """
    Badges earned for skill verification
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_skill = models.ForeignKey(
        UserSkill,
        on_delete=models.CASCADE,
        related_name='badges'
    )
    
    badge_type = models.CharField(
        max_length=30,
        choices=[
            ('self_declared', 'Self Declared'),
            ('peer_verified', 'Peer Verified'),
            ('portfolio_verified', 'Portfolio Verified'),
            ('challenge_winner', 'Challenge Winner'),
            ('expert_verified', 'Expert Verified'),
            ('org_verified', 'Organization Verified'),
            ('ai_verified', 'AI Verified'),
            ('top_teacher', 'Top Teacher'),
            ('quick_responder', 'Quick Responder'),
        ],
        default='self_declared'
    )
    
    # Badge metadata
    badge_name = models.CharField(max_length=100)
    badge_description = models.TextField(blank=True)
    badge_icon = models.CharField(max_length=50, blank=True)
    badge_color = models.CharField(max_length=7, default='#000000')
    
    # Badge level/tier
    level = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    
    # Validity
    is_active = models.BooleanField(default=True)
    expires_at = models.DateField(null=True, blank=True)
    
    # Stats
    earned_count = models.IntegerField(default=1, help_text="How many times earned")
    
    earned_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-earned_at']
        indexes = [
            models.Index(fields=['user_skill', 'badge_type']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"Badge: {self.badge_name} - {self.user_skill}"


class VerificationRequest(models.Model):
    """
    Requests for skill verification
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_skill = models.ForeignKey(
        UserSkill,
        on_delete=models.CASCADE,
        related_name='verification_requests'
    )
    
    verification_type = models.CharField(
        max_length=30,
        choices=[
            ('peer_endorsement', 'Peer Endorsement'),
            ('portfolio_review', 'Portfolio Review'),
            ('challenge', 'Challenge'),
            ('expert_review', 'Expert Review'),
            ('ai_scan', 'AI Scan'),
        ]
    )
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('rejected', 'Rejected'),
            ('expired', 'Expired'),
        ],
        default='pending'
    )
    
    notes = models.TextField(blank=True)
    
    # Processing
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_verifications'
    )
    
    completed_at = models.DateTimeField(null=True, blank=True)
    result = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_skill', 'status']),
            models.Index(fields=['verification_type', 'status']),
        ]
    
    def __str__(self):
        return f"Verification Request: {self.user_skill} - {self.verification_type}"

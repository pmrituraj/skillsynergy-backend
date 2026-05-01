"""
Organizations models for SkillSynergy
"""
from django.db import models
from skillsynergy_backend.users.models import User
from skillsynergy_backend.skills.models import Skill
import uuid


class Organization(models.Model):
    """
    Organizations/groups on the platform
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    
    # Organization type
    org_type = models.CharField(
        max_length=30,
        choices=[
            ('university', 'University/School'),
            ('company', 'Company'),
            ('nonprofit', 'Non-Profit'),
            ('community', 'Community Group'),
            ('government', 'Government'),
            ('other', 'Other'),
        ],
        default='community'
    )
    
    # Branding
    logo = models.ImageField(upload_to='organizations/logos/', null=True, blank=True)
    banner = models.ImageField(upload_to='organizations/banners/', null=True, blank=True)
    primary_color = models.CharField(max_length=7, default='#0066cc')
    secondary_color = models.CharField(max_length=7, default='#ffffff')
    
    # Contact
    website = models.URLField(blank=True)
    admin_email = models.EmailField()
    admin_name = models.CharField(max_length=200, blank=True)
    
    # Settings
    is_public = models.BooleanField(default=True, help_text="Visible in organization directory")
    requires_approval = models.BooleanField(default=True, help_text="Require admin approval to join")
    allow_external_swaps = models.BooleanField(default=True, help_text="Allow swaps with non-members")
    
    # Integration
    integration_token = models.CharField(max_length=100, unique=True, blank=True)
    api_enabled = models.BooleanField(default=False)
    widget_enabled = models.BooleanField(default=False)
    
    # Custom settings
    custom_fields = models.JSONField(default=dict, blank=True)
    custom_filters = models.JSONField(default=dict, blank=True)
    
    # SSO settings
    sso_enabled = models.BooleanField(default=False)
    sso_provider = models.CharField(
        max_length=20,
        choices=[
            ('google', 'Google'),
            ('microsoft', 'Microsoft'),
            ('okta', 'Okta'),
            ('saml', 'SAML'),
        ],
        blank=True
    )
    sso_config = models.JSONField(default=dict, blank=True)
    
    # Stats
    member_count = models.IntegerField(default=0)
    total_swaps = models.IntegerField(default=0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['org_type']),
            models.Index(fields=['is_public', 'is_active']),
        ]
    
    def __str__(self):
        return self.name


class OrganizationMember(models.Model):
    """
    Organization membership
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='members'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='organization_memberships'
    )
    
    # Role
    role = models.CharField(
        max_length=20,
        choices=[
            ('admin', 'Admin'),
            ('moderator', 'Moderator'),
            ('member', 'Member'),
        ],
        default='member'
    )
    
    # Membership status
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Approval'),
            ('active', 'Active'),
            ('suspended', 'Suspended'),
            ('removed', 'Removed'),
        ],
        default='pending'
    )
    
    # Custom user data for this org
    employee_id = models.CharField(max_length=100, blank=True)
    department = models.CharField(max_length=200, blank=True)
    custom_data = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    joined_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_memberships'
    )
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['organization', 'user']
        ordering = ['-joined_at']
        indexes = [
            models.Index(fields=['organization', 'status']),
            models.Index(fields=['user', 'status']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.organization.name} ({self.role})"


class OrganizationInvite(models.Model):
    """
    Organization invitation codes
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='invites'
    )
    
    # Invite code
    code = models.CharField(max_length=50, unique=True)
    
    # Invite details
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_org_invites'
    )
    
    # Restrictions
    email_domain = models.CharField(
        max_length=100,
        blank=True,
        help_text="Restrict to specific email domain (e.g., @university.edu)"
    )
    max_uses = models.IntegerField(
        null=True,
        blank=True,
        help_text="Maximum number of times this code can be used"
    )
    uses_count = models.IntegerField(default=0)
    
    # Auto-assign role
    auto_assign_role = models.CharField(
        max_length=20,
        choices=[
            ('admin', 'Admin'),
            ('moderator', 'Moderator'),
            ('member', 'Member'),
        ],
        default='member'
    )
    
    # Validity
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['organization', 'is_active']),
        ]
    
    def __str__(self):
        return f"Invite: {self.code} for {self.organization.name}"


class OrganizationSkill(models.Model):
    """
    Skills curated/featured by organizations
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='featured_skills'
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    
    # Priority/ordering
    priority = models.IntegerField(default=0)
    
    # Custom settings
    is_required = models.BooleanField(default=False, help_text="Required for all members")
    is_featured = models.BooleanField(default=False, help_text="Featured in org dashboard")
    
    # Custom description for this org
    custom_description = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['organization', 'skill']
        ordering = ['-priority', 'skill__name']
    
    def __str__(self):
        return f"{self.organization.name} - {self.skill.name}"


class OrganizationChallenge(models.Model):
    """
    Organization-specific challenges and events
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='challenges'
    )
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # Challenge type
    challenge_type = models.CharField(
        max_length=30,
        choices=[
            ('skill_week', 'Skill Week'),
            ('swap_marathon', 'Swap Marathon'),
            ('learning_sprint', 'Learning Sprint'),
            ('hackathon', 'Hackathon'),
            ('workshop', 'Workshop'),
            ('other', 'Other'),
        ],
        default='skill_week'
    )
    
    # Skills involved
    skills = models.ManyToManyField(Skill, related_name='org_challenges', blank=True)
    
    # Timing
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    
    # Requirements
    min_swaps = models.IntegerField(default=1)
    min_participants = models.IntegerField(default=2)
    
    # Rewards/Recognition
    rewards_description = models.TextField(blank=True)
    completion_badge_name = models.CharField(max_length=100, blank=True)
    
    # Participation tracking
    participant_count = models.IntegerField(default=0)
    swap_count = models.IntegerField(default=0)
    
    # Visibility
    is_public = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_org_challenges'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['organization', 'is_active']),
            models.Index(fields=['start_date', 'end_date']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.organization.name}"


class OrganizationAnalytics(models.Model):
    """
    Analytics and metrics for organizations
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='analytics'
    )
    
    # Date for this snapshot
    date = models.DateField()
    
    # Metrics
    active_members = models.IntegerField(default=0)
    new_members = models.IntegerField(default=0)
    total_swaps = models.IntegerField(default=0)
    completed_swaps = models.IntegerField(default=0)
    total_skills = models.IntegerField(default=0)
    top_skills = models.JSONField(default=list, blank=True)
    
    # Engagement
    avg_swaps_per_member = models.FloatField(default=0.0)
    avg_rating = models.FloatField(default=0.0)
    
    # Additional metrics
    custom_metrics = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['organization', 'date']
        ordering = ['-date']
        indexes = [
            models.Index(fields=['organization', '-date']),
        ]
    
    def __str__(self):
        return f"Analytics for {self.organization.name} on {self.date}"

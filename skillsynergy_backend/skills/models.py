"""
Skills models for SkillSynergy
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from skillsynergy_backend.users import models as users_models
import uuid


class Skill(models.Model):
    """
    Master skill/tag model
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        'SkillCategory',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='skills'
    )
    
    # Popularity metrics
    total_users = models.IntegerField(default=0)
    total_swaps = models.IntegerField(default=0)
    trending_score = models.FloatField(default=0.0)
    
    # Icon/Image
    icon = models.CharField(max_length=50, blank=True, help_text="Icon name or emoji")
    image = models.ImageField(upload_to='skills/', null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['-trending_score']),
            models.Index(fields=['-total_users']),
        ]
    
    def __str__(self):
        return self.name
    
    def increment_user_count(self):
        """Increment total users count"""
        self.total_users += 1
        self.save()
    
    def increment_swap_count(self):
        """Increment total swaps count"""
        self.total_swaps += 1
        self.save()


class SkillCategory(models.Model):
    """
    Skill categories for organization
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default='#000000', help_text="Hex color code")
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'Skill Categories'
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name


class UserSkill(models.Model):
    """
    Skills associated with users
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(users_models.User, on_delete=models.CASCADE, related_name='user_skills')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='user_skills')
    
    # Skill type
    is_offering = models.BooleanField(default=False, help_text="User can teach this skill")
    is_learning = models.BooleanField(default=False, help_text="User wants to learn this skill")
    
    # Proficiency level
    proficiency = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ],
        default='beginner'
    )
    
    # Years of experience (for offered skills)
    years_experience = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(50)]
    )
    
    # Verification status
    is_verified = models.BooleanField(default=False)
    verification_level = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text="0=None, 1=Self, 2=Peer, 3=Portfolio, 4=Challenge, 5=Expert"
    )
    
    # Self-declared description
    description = models.TextField(blank=True, help_text="How/why this skill matters to you")
    
    # Stats
    times_taught = models.IntegerField(default=0)
    times_learned = models.IntegerField(default=0)
    endorsement_count = models.IntegerField(default=0)
    
    # Visibility
    is_visible = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'skill']
        ordering = ['-is_offering', '-verification_level', '-endorsement_count']
        indexes = [
            models.Index(fields=['user', 'is_offering']),
            models.Index(fields=['skill', 'is_offering']),
            models.Index(fields=['-verification_level']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.skill.name} ({self.proficiency})"
    
    def increment_taught(self):
        """Increment times taught counter"""
        self.times_taught += 1
        self.save()
    
    def increment_learned(self):
        """Increment times learned counter"""
        self.times_learned += 1
        self.save()


class SkillTag(models.Model):
    """
    Additional tags for skills for better discovery
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True)
    skills = models.ManyToManyField(Skill, related_name='tags', blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class SkillRecommendation(models.Model):
    """
    AI-powered skill recommendations for users
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(users_models.User, on_delete=models.CASCADE, related_name='skill_recommendations')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    
    recommendation_type = models.CharField(
        max_length=20,
        choices=[
            ('learn', 'Recommended to Learn'),
            ('teach', 'Recommended to Teach'),
            ('trending', 'Trending Skill'),
            ('complementary', 'Complementary Skill'),
        ],
        default='learn'
    )
    
    confidence_score = models.FloatField(
        default=0.5,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence in this recommendation"
    )
    
    reason = models.TextField(blank=True, help_text="Why this skill is recommended")
    
    # User feedback
    is_accepted = models.BooleanField(null=True, blank=True)
    is_dismissed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-confidence_score', '-created_at']
        unique_together = ['user', 'skill', 'recommendation_type']
    
    def __str__(self):
        return f"{self.user.email} - {self.skill.name} ({self.recommendation_type})"

from django.contrib import admin
from skillsynergy_backend.verification.models import (
    PortfolioProof, Endorsement, Challenge, SkillChallengeSubmission,
    ExpertReview, UserSkillBadge, VerificationRequest)

@admin.register(Endorsement)
class EndorsementAdmin(admin.ModelAdmin):
    list_display = ['endorser', 'endorsed_skill', 'rating', 'is_verified', 'created_at']
    list_filter = ['is_verified', 'relationship_strength']

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ['title', 'skill', 'difficulty', 'challenge_type', 'is_active']
    list_filter = ['difficulty', 'challenge_type', 'is_active']

@admin.register(UserSkillBadge)
class UserSkillBadgeAdmin(admin.ModelAdmin):
    list_display = ['user_skill', 'badge_type', 'badge_name', 'level', 'is_active']
    list_filter = ['badge_type', 'is_active']

admin.site.register(PortfolioProof)
admin.site.register(SkillChallengeSubmission)
admin.site.register(ExpertReview)
admin.site.register(VerificationRequest)

from rest_framework import serializers
from skillsynergy_backend.verification.models import (
    PortfolioProof, Endorsement, Challenge, SkillChallengeSubmission,
    ExpertReview, UserSkillBadge, VerificationRequest)

class PortfolioProofSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioProof
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class EndorsementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Endorsement
        fields = '__all__'
        read_only_fields = ['id', 'endorser', 'created_at']

class ChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Challenge
        fields = '__all__'
        read_only_fields = ['id', 'total_attempts', 'total_passes', 'average_score', 'created_at']

class SkillChallengeSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillChallengeSubmission
        fields = '__all__'
        read_only_fields = ['id', 'started_at', 'created_at']

class ExpertReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpertReview
        fields = '__all__'
        read_only_fields = ['id', 'expert', 'created_at']

class UserSkillBadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSkillBadge
        fields = '__all__'
        read_only_fields = ['id', 'earned_at']

class VerificationRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = VerificationRequest
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

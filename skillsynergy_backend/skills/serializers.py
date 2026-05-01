from rest_framework import serializers
from skillsynergy_backend.skills.models import Skill, SkillCategory, UserSkill, SkillTag, SkillRecommendation

class SkillCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'order']

class SkillSerializer(serializers.ModelSerializer):
    category_detail = SkillCategorySerializer(source='category', read_only=True)
    class Meta:
        model = Skill
        fields = ['id', 'name', 'description', 'category', 'category_detail',
                  'total_users', 'total_swaps', 'trending_score', 'icon', 'is_active', 'created_at']
        read_only_fields = ['id', 'total_users', 'total_swaps', 'trending_score', 'created_at']

class UserSkillSerializer(serializers.ModelSerializer):
    skill_detail = SkillSerializer(source='skill', read_only=True)
    class Meta:
        model = UserSkill
        fields = ['id', 'user', 'skill', 'skill_detail', 'is_offering', 'is_learning',
                  'proficiency', 'years_experience', 'is_verified', 'verification_level',
                  'description', 'times_taught', 'times_learned', 'endorsement_count',
                  'is_visible', 'created_at']
        read_only_fields = ['id', 'is_verified', 'verification_level',
                            'times_taught', 'times_learned', 'endorsement_count', 'created_at']

class SkillTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillTag
        fields = ['id', 'name', 'skills']

class SkillRecommendationSerializer(serializers.ModelSerializer):
    skill_detail = SkillSerializer(source='skill', read_only=True)
    class Meta:
        model = SkillRecommendation
        fields = ['id', 'user', 'skill', 'skill_detail', 'recommendation_type',
                  'confidence_score', 'reason', 'is_accepted', 'is_dismissed', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

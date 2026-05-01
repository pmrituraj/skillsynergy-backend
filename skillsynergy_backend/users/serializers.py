"""
Serializers for User app
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserSettings, UserConnection, UserAvailability

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Main user serializer
    """
    full_name = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'bio', 'avatar',
            'location', 'timezone', 'latitude', 'longitude',
            'profile_visibility', 'show_location', 'show_email',
            'is_available_now', 'availability_status',
            'total_swaps', 'completed_swaps', 'rating_average', 'rating_count',
            'trust_score', 'email_verified', 'phone_verified', 'identity_verified',
            'linkedin_url', 'github_url', 'portfolio_url',
            'created_at', 'last_active'
        ]
        read_only_fields = [
            'id', 'total_swaps', 'completed_swaps', 'rating_average',
            'rating_count', 'trust_score', 'email_verified', 'phone_verified',
            'identity_verified', 'created_at', 'last_active'
        ]


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration
    """
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['email', 'username', 'password', 'password_confirm', 'full_name']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data['username'],
            password=validated_data['password'],
            full_name=validated_data.get('full_name', '')
        )
        # Create default settings
        UserSettings.objects.create(user=user)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Detailed user profile with stats
    """
    skills_count = serializers.SerializerMethodField()
    offering_count = serializers.SerializerMethodField()
    learning_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'bio', 'avatar',
            'location', 'timezone', 'profile_visibility',
            'is_available_now', 'availability_status',
            'total_swaps', 'completed_swaps', 'rating_average', 'rating_count',
            'trust_score', 'email_verified', 'phone_verified', 'identity_verified',
            'linkedin_url', 'github_url', 'portfolio_url',
            'skills_count', 'offering_count', 'learning_count',
            'created_at', 'last_active'
        ]
        read_only_fields = ['id', 'email', 'created_at']
    
    def get_skills_count(self, obj):
        return obj.user_skills.count()
    
    def get_offering_count(self, obj):
        return obj.user_skills.filter(is_offering=True).count()
    
    def get_learning_count(self, obj):
        return obj.user_skills.filter(is_learning=True).count()


class UserSettingsSerializer(serializers.ModelSerializer):
    """
    User settings serializer
    """
    class Meta:
        model = UserSettings
        fields = [
            'email_notifications', 'push_notifications', 'sms_notifications',
            'notify_swap_requests', 'notify_messages', 'notify_endorsements',
            'notify_verification_updates', 'notify_quick_help_requests',
            'allow_ai_matching', 'show_in_discovery', 'allow_anonymous_swaps',
            'calendar_sync_enabled', 'calendar_provider',
            'language', 'date_format'
        ]


class UserConnectionSerializer(serializers.ModelSerializer):
    """
    User connections serializer
    """
    from_user_details = UserSerializer(source='from_user', read_only=True)
    to_user_details = UserSerializer(source='to_user', read_only=True)
    
    class Meta:
        model = UserConnection
        fields = [
            'id', 'from_user', 'to_user', 'status',
            'from_user_details', 'to_user_details',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserAvailabilitySerializer(serializers.ModelSerializer):
    """
    User availability schedule serializer
    """
    day_name = serializers.SerializerMethodField()
    
    class Meta:
        model = UserAvailability
        fields = [
            'id', 'day_of_week', 'day_name', 'start_time',
            'end_time', 'is_available'
        ]
        read_only_fields = ['id']
    
    def get_day_name(self, obj):
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        return days[obj.day_of_week]


class UserPublicSerializer(serializers.ModelSerializer):
    """
    Public user info (limited fields)
    """
    class Meta:
        model = User
        fields = [
            'id', 'username', 'full_name', 'avatar', 'bio',
            'rating_average', 'rating_count', 'trust_score',
            'total_swaps', 'completed_swaps', 'created_at'
        ]
        read_only_fields = fields

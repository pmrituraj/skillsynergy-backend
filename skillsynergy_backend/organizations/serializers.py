from rest_framework import serializers
from skillsynergy_backend.organizations.models import (
    Organization, OrganizationMember, OrganizationInvite,
    OrganizationSkill, OrganizationChallenge)

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = '__all__'
        read_only_fields = ['id', 'member_count', 'total_swaps', 'created_at']

class OrganizationMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationMember
        fields = '__all__'
        read_only_fields = ['id', 'joined_at']

class OrganizationInviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationInvite
        fields = '__all__'
        read_only_fields = ['id', 'uses_count', 'created_at']

class OrganizationSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationSkill
        fields = '__all__'

class OrganizationChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationChallenge
        fields = '__all__'
        read_only_fields = ['id', 'participant_count', 'swap_count', 'created_at']

from rest_framework import serializers
from skillsynergy_backend.swaps.models import Swap, SwapProof, SwapFeedback, SwapSchedule, QuickHelpRequest, QuickHelpRating

class SwapSerializer(serializers.ModelSerializer):
    class Meta:
        model = Swap
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class SwapProofSerializer(serializers.ModelSerializer):
    class Meta:
        model = SwapProof
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

class SwapFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = SwapFeedback
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

class SwapScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = SwapSchedule
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

class QuickHelpRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuickHelpRequest
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class QuickHelpRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuickHelpRating
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

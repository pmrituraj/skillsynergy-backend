from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from skillsynergy_backend.swaps.models import Swap, SwapProof, SwapFeedback, SwapSchedule, QuickHelpRequest, QuickHelpRating
from skillsynergy_backend.swaps.serializers import (
    SwapSerializer, SwapProofSerializer, SwapFeedbackSerializer,
    SwapScheduleSerializer, QuickHelpRequestSerializer, QuickHelpRatingSerializer)

class SwapViewSet(viewsets.ModelViewSet):
    serializer_class = SwapSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'format', 'location_type']

    def get_queryset(self):
        user = self.request.user
        return Swap.objects.filter(initiator=user) | Swap.objects.filter(receiver=user)

    def perform_create(self, serializer):
        serializer.save(initiator=self.request.user)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        swap = self.get_object()
        swap.status = 'accepted'
        swap.save()
        return Response(SwapSerializer(swap).data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        swap = self.get_object()
        swap.status = 'cancelled'
        swap.cancelled_by = request.user
        swap.cancellation_reason = request.data.get('reason', '')
        swap.save()
        return Response(SwapSerializer(swap).data)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        from django.utils import timezone
        swap = self.get_object()
        swap.status = 'completed'
        swap.completed_at = timezone.now()
        swap.save()
        return Response(SwapSerializer(swap).data)

class SwapProofViewSet(viewsets.ModelViewSet):
    serializer_class = SwapProofSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SwapProof.objects.filter(submitted_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(submitted_by=self.request.user)

class SwapFeedbackViewSet(viewsets.ModelViewSet):
    serializer_class = SwapFeedbackSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SwapFeedback.objects.filter(reviewer=self.request.user)

    def perform_create(self, serializer):
        serializer.save(reviewer=self.request.user)

class SwapScheduleViewSet(viewsets.ModelViewSet):
    serializer_class = SwapScheduleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SwapSchedule.objects.filter(proposed_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(proposed_by=self.request.user)

class QuickHelpRequestViewSet(viewsets.ModelViewSet):
    serializer_class = QuickHelpRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'skill']

    def get_queryset(self):
        return QuickHelpRequest.objects.filter(status='open') | \
               QuickHelpRequest.objects.filter(requester=self.request.user)

    def perform_create(self, serializer):
        from django.utils import timezone
        import datetime
        serializer.save(
            requester=self.request.user,
            expires_at=timezone.now() + datetime.timedelta(hours=24)
        )

class QuickHelpRatingViewSet(viewsets.ModelViewSet):
    serializer_class = QuickHelpRatingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return QuickHelpRating.objects.filter(rater=self.request.user)

    def perform_create(self, serializer):
        serializer.save(rater=self.request.user)

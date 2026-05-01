from rest_framework import viewsets, permissions
from skillsynergy_backend.verification.models import (
    PortfolioProof, Endorsement, Challenge, SkillChallengeSubmission,
    ExpertReview, UserSkillBadge, VerificationRequest)
from skillsynergy_backend.verification.serializers import (
    PortfolioProofSerializer, EndorsementSerializer, ChallengeSerializer,
    SkillChallengeSubmissionSerializer, ExpertReviewSerializer,
    UserSkillBadgeSerializer, VerificationRequestSerializer)

class PortfolioProofViewSet(viewsets.ModelViewSet):
    serializer_class = PortfolioProofSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PortfolioProof.objects.filter(user_skill__user=self.request.user)

class EndorsementViewSet(viewsets.ModelViewSet):
    serializer_class = EndorsementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Endorsement.objects.filter(endorser=self.request.user) | \
               Endorsement.objects.filter(endorsed_skill__user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(endorser=self.request.user)

class ChallengeViewSet(viewsets.ModelViewSet):
    queryset = Challenge.objects.filter(is_active=True)
    serializer_class = ChallengeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class SkillChallengeSubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = SkillChallengeSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SkillChallengeSubmission.objects.filter(user_skill__user=self.request.user)

class ExpertReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ExpertReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ExpertReview.objects.filter(expert=self.request.user) | \
               ExpertReview.objects.filter(user_skill__user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(expert=self.request.user)

class UserSkillBadgeViewSet(viewsets.ModelViewSet):
    serializer_class = UserSkillBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserSkillBadge.objects.filter(user_skill__user=self.request.user)

class VerificationRequestViewSet(viewsets.ModelViewSet):
    serializer_class = VerificationRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return VerificationRequest.objects.filter(user_skill__user=self.request.user)

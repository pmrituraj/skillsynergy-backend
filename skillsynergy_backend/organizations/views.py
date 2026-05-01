from rest_framework import viewsets, permissions
from skillsynergy_backend.organizations.models import (
    Organization, OrganizationMember, OrganizationInvite,
    OrganizationSkill, OrganizationChallenge)
from skillsynergy_backend.organizations.serializers import (
    OrganizationSerializer, OrganizationMemberSerializer, OrganizationInviteSerializer,
    OrganizationSkillSerializer, OrganizationChallengeSerializer)

class OrganizationViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Organization.objects.filter(is_active=True, is_public=True)

class OrganizationMemberViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationMemberSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return OrganizationMember.objects.filter(user=self.request.user)

class OrganizationInviteViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationInviteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return OrganizationInvite.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class OrganizationSkillViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSkillSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        org_id = self.request.query_params.get('organization')
        if org_id:
            return OrganizationSkill.objects.filter(organization_id=org_id)
        return OrganizationSkill.objects.all()

class OrganizationChallengeViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationChallengeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return OrganizationChallenge.objects.filter(is_active=True)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

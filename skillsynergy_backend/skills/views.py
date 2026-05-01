from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from skillsynergy_backend.skills.models import Skill, SkillCategory, UserSkill, SkillTag, SkillRecommendation
from skillsynergy_backend.skills.serializers import (
    SkillSerializer, SkillCategorySerializer, UserSkillSerializer,
    SkillTagSerializer, SkillRecommendationSerializer)

class SkillCategoryViewSet(viewsets.ModelViewSet):
    queryset = SkillCategory.objects.all()
    serializer_class = SkillCategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name']
    ordering = ['order', 'name']

class SkillViewSet(viewsets.ModelViewSet):
    queryset = Skill.objects.filter(is_active=True).select_related('category')
    serializer_class = SkillSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'trending_score', 'total_users']
    ordering = ['name']

    @action(detail=False, methods=['get'])
    def trending(self, request):
        skills = Skill.objects.filter(is_active=True).order_by('-trending_score')[:10]
        return Response(SkillSerializer(skills, many=True).data)

    @action(detail=False, methods=['get'])
    def popular(self, request):
        skills = Skill.objects.filter(is_active=True).order_by('-total_users')[:10]
        return Response(SkillSerializer(skills, many=True).data)

class UserSkillViewSet(viewsets.ModelViewSet):
    serializer_class = UserSkillSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['is_offering', 'is_learning', 'proficiency', 'is_verified']
    search_fields = ['skill__name']

    def get_queryset(self):
        target = self.request.query_params.get('user_id')
        if target:
            return UserSkill.objects.filter(user_id=target, is_visible=True)
        return UserSkill.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def my_offering(self, request):
        qs = UserSkill.objects.filter(user=request.user, is_offering=True)
        return Response(UserSkillSerializer(qs, many=True).data)

    @action(detail=False, methods=['get'])
    def my_learning(self, request):
        qs = UserSkill.objects.filter(user=request.user, is_learning=True)
        return Response(UserSkillSerializer(qs, many=True).data)

class SkillTagViewSet(viewsets.ModelViewSet):
    queryset = SkillTag.objects.all()
    serializer_class = SkillTagSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class SkillRecommendationViewSet(viewsets.ModelViewSet):
    serializer_class = SkillRecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SkillRecommendation.objects.filter(user=self.request.user, is_dismissed=False)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        rec = self.get_object()
        rec.is_accepted = True
        rec.save()
        return Response({'status': 'accepted'})

    @action(detail=True, methods=['post'])
    def dismiss(self, request, pk=None):
        rec = self.get_object()
        rec.is_dismissed = True
        rec.save()
        return Response({'status': 'dismissed'})

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from skillsynergy_backend.users.models import UserSettings, UserConnection, UserAvailability
from skillsynergy_backend.users.serializers import (
    UserSerializer, UserRegistrationSerializer, UserProfileSerializer,
    UserSettingsSerializer, UserConnectionSerializer, UserAvailabilitySerializer,
    UserPublicSerializer
)

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = User.objects.filter(is_active=True)
        skills = self.request.query_params.get('skills')
        if skills:
            queryset = queryset.filter(
                user_skills__skill__id__in=skills.split(',')
            ).distinct()
        location = self.request.query_params.get('location')
        if location:
            queryset = queryset.filter(location__icontains=location)
        if self.request.query_params.get('available') == 'true':
            queryset = queryset.filter(is_available_now=True)
        return queryset

    def get_serializer_class(self):
        if self.action == 'create':
            return UserRegistrationSerializer
        elif self.action in ['retrieve', 'me']:
            return UserProfileSerializer
        elif self.action == 'list':
            return UserPublicSerializer
        return UserSerializer

    @action(detail=False, methods=['get', 'put', 'patch'],
            permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        user = request.user
        if request.method == 'GET':
            return Response(UserProfileSerializer(user).data)
        partial = request.method == 'PATCH'
        serializer = UserSerializer(user, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(UserProfileSerializer(user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get', 'put'],
            permission_classes=[permissions.IsAuthenticated])
    def settings(self, request):
        user = request.user
        user_settings, _ = UserSettings.objects.get_or_create(user=user)
        if request.method == 'GET':
            return Response(UserSettingsSerializer(user_settings).data)
        serializer = UserSettingsSerializer(user_settings, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get', 'post'],
            permission_classes=[permissions.IsAuthenticated])
    def connections(self, request):
        user = request.user
        if request.method == 'GET':
            connections = (
                UserConnection.objects.filter(from_user=user) |
                UserConnection.objects.filter(to_user=user)
            )
            return Response(UserConnectionSerializer(connections, many=True).data)
        to_user_id = request.data.get('to_user')
        try:
            to_user = User.objects.get(id=to_user_id)
            connection, created = UserConnection.objects.get_or_create(
                from_user=user, to_user=to_user
            )
            return Response(
                UserConnectionSerializer(connection).data,
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get', 'post'],
            permission_classes=[permissions.IsAuthenticated])
    def availability(self, request):
        user = request.user
        if request.method == 'GET':
            availability = UserAvailability.objects.filter(user=user)
            return Response(UserAvailabilitySerializer(availability, many=True).data)
        serializer = UserAvailabilitySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'],
            permission_classes=[permissions.IsAuthenticated])
    def connect(self, request, pk=None):
        to_user = self.get_object()
        if request.user == to_user:
            return Response(
                {'error': 'Cannot connect to yourself'},
                status=status.HTTP_400_BAD_REQUEST
            )
        connection, created = UserConnection.objects.get_or_create(
            from_user=request.user, to_user=to_user
        )
        return Response(
            UserConnectionSerializer(connection).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'],
            permission_classes=[permissions.IsAuthenticated])
    def matches(self, request):
        try:
            from skillsynergy_backend.ai_matching import find_matches
            results = find_matches(request.user, limit=10)
            return Response({'matches': results})
        except Exception:
            # Fallback without AI — find users with skills you want to learn
            from skillsynergy_backend.skills.models import UserSkill
            learning_skills = UserSkill.objects.filter(
                user=request.user, is_learning=True
            ).values_list('skill_id', flat=True)
            candidates = User.objects.filter(
                is_active=True,
                user_skills__skill__in=learning_skills,
                user_skills__is_offering=True
            ).exclude(id=request.user.id).distinct()[:10]
            return Response({
                'matches': UserPublicSerializer(candidates, many=True).data
            })

    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.query_params.get('q', '')
        if not query:
            return Response({'results': []})
        users = (
            User.objects.filter(is_active=True, username__icontains=query) |
            User.objects.filter(is_active=True, full_name__icontains=query) |
            User.objects.filter(is_active=True, bio__icontains=query)
        ).distinct()[:20]
        return Response({'results': UserPublicSerializer(users, many=True).data})


class UserRegistrationView(TokenObtainPairView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            from rest_framework_simplejwt.tokens import RefreshToken
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

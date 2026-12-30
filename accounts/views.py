from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Profile
from .serializers import ProfileSerializer, RegisterSerializer


class RegisterView(generics.CreateAPIView):
    """Create a new user account and its empty profile."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "message": "Account created successfully.",
            },
            status=status.HTTP_201_CREATED,
        )


class ProfileView(generics.RetrieveUpdateAPIView):
    """Return or update the profile of the currently logged-in user."""

    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile


class APIRootView(APIView):
    """Simple health check and list of the available API endpoints."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(
            {
                "message": "Bachelor project backend is running.",
                "endpoints": {
                    "register": "/api/register/",
                    "login": "/api/login/",
                    "token_refresh": "/api/token/refresh/",
                    "profile": "/api/profile/",
                    "admin": "/admin/",
                },
            }
        )

from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import UserSerializer
from .models import User

class RegisterView(generics.CreateAPIView):
    """
    Register a new user
    POST /api/auth/register/
    """
    serializer_class = UserSerializer
    permission_classes = (permissions.AllowAny,)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        return Response({
            'user': UserSerializer(user).data,
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)

class LoginView(TokenObtainPairView):
    """
    Login and get JWT tokens
    POST /api/auth/login/
    """
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        # Add user info to the response
        user = User.objects.get(username=request.data['username'])
        return Response({
            'access': response.data['access'],
            'refresh': response.data['refresh'],
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,
                'credibility_score': user.credibility_score
            }
        })

class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Get or update current user profile
    GET/PUT /api/auth/profile/
    """
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)
    
    def get_object(self):
        return self.request.user
from django.shortcuts import render
from .serializers import LoginSerializer
from .serializers import RegisterSerializer, GetUserSerializer
from .models import Users
from django.contrib.auth import authenticate, login, logout
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import CustomTokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework_simplejwt.tokens import RefreshToken # To break the refresh token
from .serializers import ChangePasswordSerializer
from rest_framework.throttling import ScopedRateThrottle

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message':'You have registered successfully!'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class LoginView(APIView):
    throttle_scope = 'login' # Use the 'login' scope 
    throttle_classes = [ScopedRateThrottle] # Follow the rules inside settings.
    # /login endpoint -> only 3 requests per min
    # other endpoints -> follow the general rule
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']

            user = authenticate(request, email=email, password=password)
            if user is not None:
                return Response({'message':'You are logged in.'}, status=status.HTTP_200_OK)
            else:
                return Response({'message':'Invalid crendentials.'}, status=status.HTTP_401_UNAUTHORIZED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

# Log users out
class LogoutView(APIView):
    def post(self, request):
        token = RefreshToken(request.data.get('refresh')) # Hold 'request' and get 'refresh' inside 'data', then refresh it, make it invalid
        token.blacklist() # Then put it in blacklist, make it never work again.
        return Response({'message':"Token blacklisted successfully!"}, status=status.HTTP_200_OK)
        


# Please use the email as a username
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_user(request):
    user = request.user # The logged-in user
    serializer = GetUserSerializer(user)
    return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        user = request.user # Get the currect user
        serializer = ChangePasswordSerializer(user, data=request.data)
        if serializer.is_valid():
            serializer.save()

            return Response({'message':"New password has been saved successfully."}, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.middleware.csrf import get_token
from .models import ContactForm
from .serializers import ContactFormSerializer, ContactFormCreateSerializer

class ContactFormViewSet(viewsets.ModelViewSet):
    queryset = ContactForm.objects.all().order_by('-created_at')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ContactFormCreateSerializer
        return ContactFormSerializer
    
    def get_permissions(self):
        # Public endpoint - anyone can submit contact form
        if self.action == 'create':
            return [AllowAny()]
        # All other actions require authentication
        return [IsAuthenticated()]
    
    def create(self, request, *args, **kwargs):
        """
        Public endpoint for contact form submission.
        No authentication required. CSRF disabled via middleware.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            {
                'message': 'Contact form submitted successfully',
                'status': 'success'
            },
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark a contact as read (requires authentication + CSRF token)"""
        contact = self.get_object()
        contact.is_read = True
        contact.save()
        serializer = self.get_serializer(contact)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_unread(self, request, pk=None):
        """Mark a contact as unread (requires authentication + CSRF token)"""
        contact = self.get_object()
        contact.is_read = False
        contact.save()
        serializer = self.get_serializer(contact)
        return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def login_view(request):
    """
    Login endpoint for admin users.
    Sets CSRF cookie on response.
    """
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'error': 'Please provide both username and password'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = authenticate(request, username=username, password=password)
    
    if user is not None:
        if not user.is_staff:
            return Response(
                {'error': 'Access denied. Admin privileges required.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        login(request, user)
        
        # Return CSRF token in response
        response = Response({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_staff': user.is_staff,
            },
            'csrfToken': get_token(request)
        })
        
        return response
    else:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Logout endpoint for authenticated users"""
    logout(request)
    response = Response(
        {'message': 'Logout successful'}, 
        status=status.HTTP_200_OK
    )
    # Clear the session cookie
    response.delete_cookie('sessionid')
    return response

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@csrf_exempt  # GET requests shouldn't need CSRF
def check_auth(request):
    """Check if user is authenticated - no CSRF needed for GET"""
    return Response({
        'authenticated': True,
        'user': {
            'id': request.user.id,
            'username': request.user.username,
            'email': request.user.email,
            'is_staff': request.user.is_staff,
        }
    })

@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt  # GET requests shouldn't need CSRF
def get_csrf_token(request):
    """
    Endpoint to get CSRF token for authenticated requests.
    """
    return Response({'csrfToken': get_token(request)})
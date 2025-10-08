from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ContactFormViewSet, get_csrf_token, login_view, logout_view, check_auth

router = DefaultRouter()
router.register(r'contacts', ContactFormViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', login_view, name='login'),
    path('auth/logout/', logout_view, name='logout'),
    path('auth/check/', check_auth, name='check_auth'),
    path('auth/csrf/', get_csrf_token, name='csrf'),
]
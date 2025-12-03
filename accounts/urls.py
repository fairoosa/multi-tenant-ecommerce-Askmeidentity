from django.urls import path
from .views import MyTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView
from .views import TenantRegisterView, UserRegisterView, MeView



urlpatterns = [
    path('login/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('login/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path("tenant/register/", TenantRegisterView.as_view(), name="tenant-register"),
    path('employee/register/', UserRegisterView.as_view(), name='user_register'),
    path("me/", MeView.as_view(), name="me"),

]

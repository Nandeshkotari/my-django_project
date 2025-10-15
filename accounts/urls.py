from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from . import views

urlpatterns = [
    path('createteacherparent/',views.createTeacherParentView.as_view()),
    path("login/",csrf_exempt(views.sessionloginview.as_view()),name="session-login"),
    path("logout/",views.sessionlogoutview.as_view(),name="session-logout"),
    path('PasswordReset/',views.PasswordResetRequestView.as_view(),name="ResetPassword"),
    path('PasswordCofirm/',views.PasswordResetConfirmView.as_view(),name="ConfirmPassword"),
    path('gettoken/',TokenObtainPairView.as_view(),name='token_obtain_pair'),
    path('refresh/',TokenRefreshView.as_view(),name='token_refresh'),
    path('verify/', TokenVerifyView.as_view(),name='token_Verify'),
    
    


]

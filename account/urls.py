from django.urls import path

from . import views

app_name = 'account'
urlpatterns = [
    path('register', views.RegistrationAPIView.as_view(), name='register'),
    path('login', views.LoginApiView.as_view(), name='login'),
    path('login/confirm-otp', views.ConfirmLoginApiView.as_view(), name='confirm_login'),
    path('register/confirm-otp', views.ConfirmRegisterView.as_view(), name='confirm_register'),
    path('reset-password', views.ResetPasswordApiView.as_view(), name='reset_password'),
    path('reset-password/confirm-otp', views.ConfirmResetPasswordApiView.as_view(), name='confirm_reset_password'),
    path('token/refresh/', views.TokenRefreshView.as_view(), name='token_refresh'),
    path('test/', views.TestAPI.as_view(), name='test'),

    # path('test/', views.SetCookieAPIView.as_view(), name='set_cookie'),

]
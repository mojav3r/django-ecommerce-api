import random
from datetime import timedelta

from django.db.models.functions import Now
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from rest_framework_simplejwt.views import TokenViewBase

from account.models import OtpCode, User
from account.permissions import IsUnauthenticated, HasCompletedStepsPermission, HasLoginSessionPermission, \
    HasResetPassSessionPermission
from account.serializers import RegistrationSerializer, ConfirmRegisterSerializer, LoginSerializer, \
    ConfirmLoginSerializer, ResetPasswordSerializer, ConfirmResetPasswordSerializer
from utils import send_otp_code


@extend_schema(tags=['Account API'])
class RegistrationAPIView(APIView):
    """
    The first step in the registration process involves validating the
     entered information and then sending a one-time password (OTP).
    """
    serializer_class = RegistrationSerializer
    permission_classes = (IsUnauthenticated,)

    # parser_classes = (MultiPartParser,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        if serializer.is_valid():
            registration_data = serializer.save()
            otp = OtpCode.objects.filter(phone__iexact=serializer.validated_data['phone'],
                                         exp_time__gte=Now() - timedelta(days=0, minutes=5))
            if otp.exists():
                return Response({'data': 'ما قبلا یک کد برای شما ارسال کرده ایم'}, status=status.HTTP_400_BAD_REQUEST)
            else:
                random_code = random.randint(10000, 99999)
                OtpCode.objects.create(phone=serializer.validated_data['phone'], code=random_code,
                                       exp_time=Now() + timedelta(days=0, minutes=5))
                send_otp_code(serializer.validated_data['phone'], random_code)

                # return Response(serializer.data, status=status.HTTP_200_OK)
                # TODO: CHANGE RESPONSE
                print(registration_data)
                response = Response({'code': random_code}, status=status.HTTP_200_OK)
                # response.set_cookie('registration_data', registration_data, max_age=900)
                return response
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Account API'])
class ConfirmRegisterView(APIView):
    """
    Validating the entered one-time password (OTP) and then creating a user account and generating tokens
    """
    serializer_class = ConfirmRegisterSerializer
    permission_classes = (IsUnauthenticated, HasCompletedStepsPermission)

    # parser_classes = (MultiPartParser,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            user = User.objects.get(id=int(serializer.data['id']))
            access = AccessToken.for_user(user)
            refresh = RefreshToken.for_user(user)
            return Response(
                {'access': f'{access}', 'refresh': f'{refresh}', 'first_name': user.first_name,
                 'last_name': user.last_name,
                 'phone': user.phone}, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Account API'])
class LoginApiView(APIView):
    """
    Login with password and one-time password (OTP). If the password is not sent,a one-time code
     will be sent for the phone number, and the login process can continue through the /login/confirm-otp/
    """
    serializer_class = LoginSerializer
    permission_classes = (IsUnauthenticated,)

    # parser_classes = (MultiPartParser,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            if serializer.validated_data['password'] is None:
                otp = OtpCode.objects.filter(
                    phone__iexact=serializer.validated_data['phone'],
                    exp_time__gte=Now() - timedelta(days=0, minutes=5)
                )
                if otp.exists():
                    return Response({'data': 'ما قبلاً یک کد برای شما ارسال کرده ایم'},
                                    status=status.HTTP_400_BAD_REQUEST)
                else:
                    random_code = random.randint(10000, 99999)
                    OtpCode.objects.create(phone=serializer.validated_data['phone'], code=random_code,
                                           exp_time=Now() + timedelta(days=0, minutes=5))
                    send_otp_code(serializer.validated_data['phone'], random_code)
                    # return Response({'success': f'Otp Code Sent to {serializer.validated_data["phone"]}'},
                    #                 status=status.HTTP_200_OK)
                    # TODO: CHANGE RESPONSE
                    return Response({'code': random_code}, status=status.HTTP_200_OK)
            else:
                user: User = User.objects.filter(phone__iexact=serializer.validated_data['phone']).first()
                if user is not None:
                    if not user.is_active:
                        return Response({'data': 'این حساب کاربری فعال نیست'},
                                        status=status.HTTP_400_BAD_REQUEST)
                    else:
                        is_password_correct = user.check_password(serializer.validated_data['password'])
                        if is_password_correct:
                            access = AccessToken.for_user(user)
                            refresh = RefreshToken.for_user(user)

                            return Response(
                                {'access': f'{access}', 'refresh': f'{refresh}', 'first_name': user.first_name,
                                 'last_name': user.last_name,
                                 'phone': user.phone}, status=status.HTTP_200_OK)
                        else:
                            return Response({'data': 'شماره تلفن یا رمز عبور اشتباه میباشد'},
                                            status=status.HTTP_400_BAD_REQUEST)
                else:
                    return Response({'data': 'شماره تلفن یا رمز عبور اشتباه میباشد'},
                                    status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Account API'])
class ConfirmLoginApiView(APIView):
    """
    Confirming the entered one-time password (OTP) and generating tokens.
    """
    serializer_class = ConfirmLoginSerializer
    permission_classes = (IsUnauthenticated, HasLoginSessionPermission)

    # parser_classes = (MultiPartParser,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            user = User.objects.get(id=int(serializer.data['id']))
            access = AccessToken.for_user(user)
            refresh = RefreshToken.for_user(user)
            return Response(
                {'access': f'{access}', 'refresh': f'{refresh}', 'first_name': user.first_name,
                 'last_name': user.last_name,
                 'phone': user.phone}, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Account API'])
class ResetPasswordApiView(APIView):
    """
    Verifying the entered phone number and then sending a one-time password (OTP) for password recovery
    """

    serializer_class = ResetPasswordSerializer
    permission_classes = (IsUnauthenticated,)

    # parser_classes = (MultiPartParser,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            otp = OtpCode.objects.filter(phone__iexact=serializer.validated_data['phone'],
                                         exp_time__gte=Now() - timedelta(days=0, minutes=5))
            if otp.exists():
                return Response({'data': 'ما قبلاً یک کد تایید برای شما ارسال کرده ایم'},
                                status=status.HTTP_400_BAD_REQUEST)
            else:
                random_code = random.randint(10000, 99999)
                OtpCode.objects.create(phone=serializer.validated_data['phone'], code=random_code,
                                       exp_time=Now() + timedelta(days=0, minutes=5))
                send_otp_code(serializer.validated_data['phone'], random_code)

                # return Response({'success': f'Otp Code Sent to {serializer.validated_data["phone"]}'},
                #                 status=status.HTTP_200_OK)
                # TODO: CHANGE RESPONSE
                return Response({'code': random_code}, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Account API'])
class ConfirmResetPasswordApiView(APIView):
    """
    Verifying the entered one-time password (OTP) and then registering a new password for the user.
    """

    serializer_class = ConfirmResetPasswordSerializer
    permission_classes = (IsUnauthenticated, HasResetPassSessionPermission)

    # parser_classes = (MultiPartParser,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            # Change password
            return Response({'data': f'رمز عبور با موفقیت تغییر یافت'},
                            status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Account API'])
class TokenRefreshView(TokenViewBase):
    """
    Takes a refresh type JSON web token and returns an access type JSON web
    token if the refresh token is valid.
    """

    _serializer_class = api_settings.TOKEN_REFRESH_SERIALIZER


token_refresh = TokenRefreshView.as_view()


@extend_schema(tags=['Test API'])
class TestAPI(APIView):
    def get(self, request):
        return Response(status=status.HTTP_500_INTERNAL_SERVER_ERROR)

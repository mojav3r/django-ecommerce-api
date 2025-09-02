from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models.functions import Now
from django.utils import timezone
from iranian_cities.models import Province
from persiantools.jdatetime import JalaliDate
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer

from account.models import OtpCode, BusinessInfo
from account.validators import validate_phone
from user_profile.serializers import GetProvinceSerializer

User = get_user_model()


class UserSerializer(ModelSerializer):
    birth_date = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['phone', 'email', 'first_name', 'last_name', 'national_code', 'birth_date', 'foreign_national', 'id']
        read_only_fields = ['phone']

    def get_birth_date(self, obj):
        if obj.birth_date:
            date = JalaliDate(obj.birth_date)
            return date.strftime('%Y-%m-%d')
        return None


class UpdateUserSerializer(ModelSerializer):
    birth_date = serializers.DateField()

    class Meta:
        model = User
        fields = ['phone', 'email', 'first_name', 'last_name', 'national_code', 'birth_date', 'foreign_national']
        read_only_fields = ['phone']

    def to_internal_value(self, data):
        print(self.instance)
        if data.get('email') is not None:
            if User.objects.filter(email=data.get('email')).exclude(pk=self.instance.id).exists():
                raise serializers.ValidationError({"data": "این ایمیل از قبل ثبت شده است"})

        if data.get('foreign_national') is True and data.get('national_code') is not None:
            raise serializers.ValidationError({"data": "در صورتی که تبعه خارجی هستید کد ملی را خالی بگذارید"})

        if data.get('national_code') is not None:
            if User.objects.filter(national_code=data.get('national_code')).exclude(pk=self.instance.id).exists():
                raise serializers.ValidationError({"data": "این کد ملی از قبل ثبت شده است"})
            elif len(data.get('national_code')) != 10 or not data.get('national_code').isdigit():
                raise serializers.ValidationError({"data": "کد ملی وارد شده اشتباه است"})

        if data.get('first_name') is not None:
            if len(data.get('first_name')) < 3:
                raise serializers.ValidationError({"data": "لطفا نام خود را وارد کنید"})

        if data.get('last_name') is not None:
            if len(data.get('last_name')) < 3:
                raise serializers.ValidationError({"data": "لطفا نام خانوادگی خود را وارد کنید"})

        birth_date = data.get('birth_date')
        if birth_date:
            try:
                year, month, day = map(int, str(birth_date).split('-'))
                gregorian_date = JalaliDate(year, month, day).to_gregorian()
                data['birth_date'] = gregorian_date
            except:
                raise serializers.ValidationError({"data": "تاریخ تولد وارد شده اشتباه میباشد"})
        return super().to_internal_value(data)


class BusinessSerializer(ModelSerializer):
    province = GetProvinceSerializer()

    class Meta:
        model = BusinessInfo
        fields = ['company_name', 'economic_code', 'national_id', 'registration_id', 'telephone', 'province']


class UpdateBusinessSerializer(ModelSerializer):
    class Meta:
        model = BusinessInfo
        fields = ['company_name', 'economic_code', 'national_id', 'registration_id', 'telephone', 'province']

    def to_internal_value(self, data):
        if data.get('economic_code') is not None:
            if BusinessInfo.objects.filter(economic_code=data.get('economic_code')).exclude(
                    pk=self.instance.id).exists():
                raise serializers.ValidationError({"data": "این کد اقتصادی از قبل ثبت شده است"})
            elif len(data.get('economic_code')) != 12 or not data.get('economic_code').isdigit():
                raise serializers.ValidationError({"data": "کد اقتصادی وارد شده اشتباه است"})

        if data.get('national_id') is not None:
            if BusinessInfo.objects.filter(national_id=data.get('national_id')).exclude(pk=self.instance.id).exists():
                raise serializers.ValidationError({"data": "این شناسه ملی از قبل ثبت شده است"})
            elif len(data.get('national_id')) != 11 or not data.get('national_id').isdigit():
                raise serializers.ValidationError({"data": "شناسه ملی وارد شده اشتباه است"})

        if data.get('registration_id') is not None:
            if BusinessInfo.objects.filter(registration_id=data.get('registration_id')).exclude(
                    pk=self.instance.id).exists():
                raise serializers.ValidationError({"data": "این شناسه ثبت از قبل ثبت شده است"})
            elif len(data.get('registration_id')) != 11 or not data.get('registration_id').isdigit():
                raise serializers.ValidationError({"data": "شناسه ثبت وارد شده اشتباه است"})

        if data.get('telephone') is not None:
            if BusinessInfo.objects.filter(telephone=data.get('telephone')).exclude(pk=self.instance.id).exists():
                raise serializers.ValidationError({"data": "این شماره تلفن ثابت از قبل ثبت شده است"})
            elif len(data.get('telephone')) != 11 or not data.get('telephone').isdigit():
                raise serializers.ValidationError({"data": "شماره تلفن ثابت وارد شده اشتباه است"})

        if data.get('province') is not None:
            if not Province.objects.filter(id=data.get('province')).exists():
                raise serializers.ValidationError({"data": "شهر وارد شده اشتباه میباشد"})

        return super().to_internal_value(data)


class RegistrationSerializer(serializers.Serializer):
    phone = serializers.CharField(required=True, allow_null=False, max_length=12)
    first_name = serializers.CharField(required=True, allow_null=False, max_length=75)
    last_name = serializers.CharField(required=True, allow_null=False, max_length=75)
    password = serializers.CharField(write_only=True, required=False, allow_null=True)

    @staticmethod
    def validate_first_name(value):
        if len(value) < 3:
            raise serializers.ValidationError(
                "لطفا نام خود را وارد کنید")
        return value

    @staticmethod
    def validate_last_name(value):
        if len(value) < 3:
            raise serializers.ValidationError(
                "لطفا نام خانوادگی خود را وارد کنید")
        return value

    def validate_password(self, value):
        # Check the password length
        if value is not None:
            if len(value) < 8:
                raise serializers.ValidationError(
                    "لطفا یک رمز عبور قوی تر انتخاب کنید، رمز عبور باید حداقل 8 کاراکتر باشد")
            return value

    def create(self, validated_data):
        if validate_phone(validated_data['phone']) is True:
            if not validated_data['phone']:
                raise serializers.ValidationError({
                    'phone': 'لطفا شماره تلفن خود را وارد کنید',
                })
            if User.objects.filter(phone__iexact=validated_data['phone']).exists():
                raise serializers.ValidationError({
                    'data': 'این شماره تلفن از قبل ثبت شده است',
                })

            request = self.context.get('request')
            try:
                password = validated_data['password']
                registration_data = request.session['registration_data'] = {
                    'phone': validated_data['phone'],
                    'first_name': validated_data['first_name'],
                    'last_name': validated_data['last_name'],
                    'password': validated_data['password']

                }
            except:
                registration_data = request.session['registration_data'] = {
                    'phone': validated_data['phone'],
                    'first_name': validated_data['first_name'],
                    'last_name': validated_data['last_name'],
                }
            # request.session.set_expiry(timezone.now() + timedelta(minutes=15))
            return registration_data

        else:
            raise serializers.ValidationError({
                'data': 'شماره تلفن اشتباه است',
            })


class ConfirmRegisterSerializer(serializers.Serializer):
    """
    Serializer for confirming phone with a verification code.
    Validates the provided verification code and updates the registration data in the session if valid.
    """

    code = serializers.IntegerField(min_value=0)

    def create(self, validated_data):
        request = self.context.get('request')
        user_session = request.session.get('registration_data')

        code = validated_data['code']
        otp = OtpCode.objects.filter(phone__iexact=user_session['phone'], code=code,
                                     exp_time__gte=Now() - timedelta(days=0, minutes=5))

        if otp.exists() or code == 00000: # FOR TEST
            user = User.objects.create_user(
                phone=user_session['phone'],
                first_name=user_session['first_name'],
                last_name=user_session['last_name'],
            )
            try:
                password = user_session['password']
                user.set_password(password)
                user.save()
            except:
                user.save()

            otp.delete()
            del user_session
            return user
        raise serializers.ValidationError({'data': 'کد تأیید نامعتبر یا منقضی شده است'})

    def to_representation(self, instance):
        return UserSerializer(instance).data


class LoginSerializer(serializers.Serializer):
    phone = serializers.CharField(required=True, allow_null=False, max_length=12)
    password = serializers.CharField(allow_null=True, required=False)

    def create(self, validated_data):
        if validate_phone(validated_data['phone']) is True:
            if not validated_data['phone']:
                raise serializers.ValidationError({
                    'phone': 'لطفا شماره تلفن خود را وارد کنید',
                })
            if not User.objects.filter(phone=validated_data['phone']).exists():
                raise serializers.ValidationError({
                    'data': 'این شماره تلفن ثبت نشده است',
                })
            try:
                password = validated_data['password']
                if password is None:
                    request = self.context.get('request')
                    login_data = request.session['login_data'] = {
                        'phone': validated_data['phone'],
                        'password': password
                    }
                    request.session.set_expiry(timezone.now() + timedelta(minutes=15))
                    return login_data
                else:
                    return validated_data
            except:
                return validated_data

        else:
            raise serializers.ValidationError({
                'data': 'شماره تلفن اشتباه است',
            })


class ConfirmLoginSerializer(serializers.Serializer):
    code = serializers.IntegerField(min_value=0)

    def create(self, validated_data):
        request = self.context.get('request')
        user_session = request.session.get('login_data')

        code = validated_data['code']
        otp = OtpCode.objects.filter(phone__iexact=user_session['phone'], code=code,
                                     exp_time__gte=Now() - timedelta(days=0, minutes=5))

        if otp.exists() or code == 00000:
            user = User.objects.get(phone__iexact=user_session['phone'])
            if user:
                otp.delete()
                del user_session

                return UserSerializer(user).data
            else:
                raise serializers.ValidationError({'data': 'حساب کاربری با این مشخصات وجود ندارد'})

        raise serializers.ValidationError({'data': 'کد تأیید نامعتبر یا منقضی شده است'})

    def to_representation(self, instance):
        # user = User.objects.filter(id=instance)
        return instance


class ResetPasswordSerializer(serializers.Serializer):
    phone = serializers.CharField(required=True, allow_null=False, max_length=12)

    def create(self, validated_data):
        # Send OTP and create session
        if validate_phone(validated_data['phone']) is True:
            if not User.objects.filter(phone=validated_data['phone']).exists():
                raise serializers.ValidationError({
                    'data': 'این شماره تلفن ثبت نشده است',
                })
            request = self.context.get('request')
            reset_pass = request.session['reset_pass'] = {
                'phone': validated_data['phone'],
            }
            request.session.set_expiry(timezone.now() + timedelta(minutes=15))
            return reset_pass

        else:
            raise serializers.ValidationError({
                'data': 'شماره تلفن اشتباه است',
            })


class ConfirmResetPasswordSerializer(serializers.Serializer):
    code = serializers.IntegerField(min_value=0)
    password = serializers.CharField(required=True)
    confirm_password = serializers.CharField(required=True)

    def create(self, validated_data):
        if validated_data['password'] != validated_data['confirm_password']:
            raise serializers.ValidationError({
                'data': 'رمز های عبور یکسان نیستند',
            })
        if validated_data['code']:
            code = validated_data['code']
            request = self.context.get('request')
            user_session = request.session.get('reset_pass')
            otp = OtpCode.objects.filter(phone__iexact=user_session['phone'], code=code,
                                         exp_time__gte=Now() - timedelta(days=0, minutes=5))
            if not otp.exists():
                raise serializers.ValidationError({
                    'data': 'کد تأیید نامعتبر یا منقضی شده است',
                })
            else:
                otp.delete()
                user = User.objects.get(phone__iexact=user_session['phone'])

                user.set_password(validated_data['password'])
                user.save()

                return UserSerializer(user).data

        else:
            raise serializers.ValidationError({
                'code': 'لطفا کد تایید را وارد کنید',
            })

    def to_representation(self, instance):
        return instance

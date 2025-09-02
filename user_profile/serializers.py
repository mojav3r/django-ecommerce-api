from iranian_cities.models import Province, City
from rest_framework import serializers

from account.models import Address, BusinessInfo, User


class GetProvinceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Province
        fields = ["name", "id"]


class GetCitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ["name", "id"]


class AddressListSerializer(serializers.ModelSerializer):
    province = GetProvinceSerializer()
    city = GetCitySerializer()
    telephone = serializers.SerializerMethodField()
    phone_number = serializers.SerializerMethodField()

    class Meta:
        model = Address
        fields = ["first_name", "last_name", "province", "city", "street_address", "postal_code", "telephone",
                  "phone_number", "id"]
        read_only_fields = ["id"]

    def get_phone_number(self, obj):
        return obj.user.phone

    def get_telephone(self, obj):
        q = BusinessInfo.objects.filter(user=obj.user)
        if q.exists():
            return q.get().telephone
        return None


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ["first_name", "last_name", "email", "company_name", "province", "city", "street_address",
                  "postal_code", "id"]
        read_only_fields = ["id"]

    def to_internal_value(self, data):
        if data.get('first_name') is not None:
            if len(data.get('first_name')) < 3:
                raise serializers.ValidationError({"data": "لطفا نام خود را وارد کنید"})
        if data.get('last_name') is not None:
            if len(data.get('last_name')) < 3:
                raise serializers.ValidationError({"data": "لطفا نام خانوادگی خود را وارد کنید"})

        if data.get('street_address') is not None:
            if len(data.get('street_address')) < 15:
                raise serializers.ValidationError({"data": "لطفاآدرس خیابان را به صورت کامل وارد کنید"})

        if data.get('postal_code') is not None:
            if len(data.get('postal_code')) != 10:
                raise serializers.ValidationError({"data": "کد پستی وارد شده اشتباه است"})

        if data.get('province') is not None:
            if not Province.objects.filter(id=data.get('province')).exists():
                raise serializers.ValidationError({"data": "استان وارد شده اشتباه میباشد"})

        if data.get('city') is not None:
            if not City.objects.filter(id=data.get('city')).exists():
                raise serializers.ValidationError({"data": "شهر وارد شده اشتباه میباشد"})

        return super().to_internal_value(data)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
    confirm_password = serializers.CharField(required=True)

    def update(self, instance, validated_data):
        user = User.objects.get(id=self.context['request'].user.pk)
        if not user.check_password(validated_data['old_password']):
            raise serializers.ValidationError({"data": "رمز عبور فعلی صحیح نمیباشد"})

        if len(validated_data['new_password']) < 8:
            raise serializers.ValidationError({
                'data': 'لطفا یک رمز عبور قوی تر انتخاب کنید، رمز عبور باید حداقل 8 کاراکتر باشد',
            })
        if validated_data['new_password'] != validated_data['confirm_password']:
            raise serializers.ValidationError({
                'data': 'رمز های عبور یکسان نیستند',
            })

        instance.set_password(validated_data['new_password'])
        instance.save()

        return instance

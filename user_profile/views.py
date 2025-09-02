from iranian_cities.models import Province, City
from rest_framework import status
from rest_framework.generics import UpdateAPIView, ListAPIView, DestroyAPIView, CreateAPIView
from rest_framework.response import Response

from account.models import User, BusinessInfo, Address
from account.permissions import IsAuthenticated
from account.serializers import UserSerializer, UpdateUserSerializer, BusinessSerializer, UpdateBusinessSerializer
from blog.pagination import PostLimitOffsetPagination
from user_profile.serializers import GetCitySerializer, GetProvinceSerializer, AddressListSerializer, AddressSerializer, \
    ChangePasswordSerializer

from drf_spectacular.utils import extend_schema


@extend_schema(tags=['Profile API'])
class PersonalInfoView(UpdateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = UpdateUserSerializer

    def get(self, request):
        user = User.objects.get(id=request.user.pk)
        serializer = UserSerializer(instance=user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        serializer = UpdateUserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            if serializer.data:
                user = User.objects.get(id=request.user.pk)
                ser = UserSerializer(instance=user)
                return Response(ser.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Profile API'])
class GetProvincesView(ListAPIView):
    queryset = Province.objects.all()
    serializer_class = GetProvinceSerializer


@extend_schema(tags=['Profile API'])
class GetCitiesView(ListAPIView):
    """
    Usage : Send Province id to get cities, example: <strong> /api/profile/get-cities/?p=8 </strong>
    """
    serializer_class = GetCitySerializer
    queryset = City.objects.none()

    def get_queryset(self):
        p = self.request.query_params.get('p')
        if p:
            queryset = City.objects.filter(province_id__exact=p, city_type=0).all()
            return queryset


@extend_schema(tags=['Profile API'])
class BusinessInfoView(UpdateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = UpdateBusinessSerializer

    def get(self, request):
        user = User.objects.get(id=request.user.pk)
        q = BusinessInfo.objects.filter(user=user)
        serializer = BusinessSerializer(instance=None)
        if q.exists():
            serializer = BusinessSerializer(instance=q.get())
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.data, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        user = User.objects.get(id=request.user.pk)
        q, created = BusinessInfo.objects.get_or_create(user=user)
        serializer = UpdateBusinessSerializer(q, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            if serializer.data:
                ser = BusinessSerializer(instance=q)
                return Response(ser.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Profile API'])
class AddressListView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = AddressListSerializer
    pagination_class = PostLimitOffsetPagination
    queryset = Address.objects.none()

    def get_queryset(self):
        queryset = Address.objects.filter(user=self.request.user).all()
        return queryset


@extend_schema(tags=['Profile API'])
class DeleteAddress(DestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = AddressListSerializer

    def get_queryset(self):
        queryset = Address.objects.filter(id=self.kwargs['pk'], user=self.request.user)
        if queryset.exists():
            return queryset

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance is None:
            return Response({
                "data": "آدرسی یافت نشد"
            }, status=status.HTTP_404_NOT_FOUND)

        self.perform_destroy(instance)
        return Response({
            "data": "آدرس با موفقیت حذف شد"
        }, status=status.HTTP_200_OK)

    def perform_destroy(self, instance):
        instance.delete()


@extend_schema(tags=['Profile API'])
class CreateAddressView(CreateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = AddressSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Profile API'])
class UpdateAddressView(UpdateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = AddressSerializer

    def get_queryset(self):
        queryset = Address.objects.filter(id=self.kwargs['pk'], user=self.request.user)
        if queryset.exists():
            return queryset


@extend_schema(tags=['Profile API'])
class ChangePasswordView(UpdateAPIView):
    queryset = User.objects.none()
    permission_classes = (IsAuthenticated,)
    serializer_class = ChangePasswordSerializer

    def get_queryset(self):
        queryset = User.objects.filter(id=self.request.user.pk)
        return queryset

    def update(self, request, *args, **kwargs):
        user = User.objects.get(id=request.user.pk)
        serializer = ChangePasswordSerializer(user, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({"data": "رمز عبور با موفقیت تغییر یافت"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

import datetime

from django.utils.timezone import make_aware
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from rest_framework import status
from rest_framework.generics import CreateAPIView, ListAPIView, DestroyAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from account.permissions import IsAuthenticated
from order.models import Order, OrderDetail, Coupon
from order.serializers import OrderDetailSerializer, OrderSerializer, OrderItemsSerializer, CouponSerializer
from product.pagination import PostLimitOffsetPagination


@extend_schema(tags=['Order API'])
class AddToOrderView(CreateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = OrderDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response({'data': 'محصول با موفقیت به سبد خرید اضافه شد'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Order API'])
class OrderListView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = OrderSerializer
    pagination_class = PostLimitOffsetPagination

    def get_queryset(self):
        queryset = ''
        user_id = self.request.user.pk
        order = Order.objects.filter(user_id=user_id, is_paid=True)
        if order.exists():
            queryset = Order.objects.filter(user_id=user_id, is_paid=True).all()

        return queryset


@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter(name='order_pk', description='payed order pk', type=int),

        ]
    )
)
@extend_schema(tags=['Order API'])
class OrderDetailView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = OrderItemsSerializer
    pagination_class = PostLimitOffsetPagination

    def get_queryset(self):
        user_id = self.request.user.pk
        order_pk = self.request.query_params.get('order_pk', None)
        if order_pk:
            order = Order.objects.filter(user_id=user_id, is_paid=True, pk=order_pk).first()
            queryset = OrderDetail.objects.filter(order=order).all()
        else:
            order = Order.objects.filter(user_id=user_id, is_paid=False).first()
            queryset = OrderDetail.objects.filter(order=order).all()

        return queryset


@extend_schema(tags=['Order API'])
class DeleteOrderItemView(DestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = OrderItemsSerializer

    def get_queryset(self):
        queryset = OrderDetail.objects.filter(id=self.kwargs['pk'], order__user=self.request.user, order__is_paid=False)
        if queryset.exists():
            return queryset

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance is None:
            return Response({
                "data": "محصولی یافت نشد"
            }, status=status.HTTP_404_NOT_FOUND)

        self.perform_destroy(instance)
        return Response({
            "data": "محصول با موفقیت از سبد خرید حذف شد"
        }, status=status.HTTP_200_OK)

    def perform_destroy(self, instance):
        instance.delete()


@extend_schema(tags=['Order API'])
class IncreaseOrderItem(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = OrderDetailSerializer

    def get(self, request, pk):
        item = OrderDetail.objects.filter(pk=pk, order__user=request.user, order__is_paid=False).first()
        if item:
            item.count += 1
            item.save()
            return Response({'count': item.count}, status=status.HTTP_200_OK)
        return Response({'data': 'محصولی یافت نشد'}, status=status.HTTP_404_NOT_FOUND)


@extend_schema(tags=['Order API'])
class DecreaseOrderItem(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = OrderDetailSerializer

    def get(self, request, pk):
        item = OrderDetail.objects.filter(pk=pk, order__user=request.user, order__is_paid=False).first()
        if item:
            if item.count >= 2:
                item.count -= 1
                item.save()
            return Response({'count': item.count}, status=status.HTTP_200_OK)
        return Response({'data': 'محصولی یافت نشد'}, status=status.HTTP_404_NOT_FOUND)


@extend_schema(tags=['Order API'])
class CouponView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CouponSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        if serializer.is_valid():
            code = serializer.validated_data['code']
            now = make_aware(datetime.datetime.now())

            user = request.user

            coupon = Coupon.objects.filter(code__exact=code, valid_from__lte=now, valid_to__gte=now, active=True)
            if coupon and not coupon.filter(used_by=user.id):
                order = Order.objects.get(user=user, is_paid=False)
                order.discount = coupon.get().discount
                order.save()
                coupon.get().used_by.add(str(request.user.id))
                return Response({'data': 'کد تخفیف با موفقیت اعمال شد'}, status=status.HTTP_200_OK)

            return Response({'data': 'کد تخفیف نا معتبر است'}, status=status.HTTP_404_NOT_FOUND)
        return Response({'data': 'کد تخفیف نا معتبر است'}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Order API'])
class OrderSummaryView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        order, created = Order.objects.get_or_create(is_paid=False, user_id=request.user.id)
        total_price = order.calculate_amount()
        total_payable = order.total_amount()

        return Response({'products': order.number_of_products(),
                         'discount': order.discount,
                         'total': total_price,
                         'total_payable': total_payable}, status=status.HTTP_200_OK)

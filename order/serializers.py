import jdatetime
from rest_framework import serializers

from order.models import Order, OrderDetail, Coupon
from product.models import Product
from persiantools.jdatetime import JalaliDate


class OrderDetailSerializer(serializers.Serializer):
    product = serializers.IntegerField(required=True, allow_null=False)
    count = serializers.IntegerField(required=True, allow_null=False)

    def to_internal_value(self, data):
        if not data.get('product'):
            raise serializers.ValidationError({
                'data': 'محصول نمیتواند خالی باشد',
            })

        if data.get('product'):
            product = Product.objects.filter(id=data.get('product'), is_active=True).first()
            if product is None:
                raise serializers.ValidationError({
                    'data': 'محصولی با این مشخصات یافت نشد',
                })

        if not data.get('count'):
            raise serializers.ValidationError({
                'data': 'تعداد نمیتواند خالی باشد',
            })
        if data.get('count'):
            if data.get('count') <= 0:
                raise serializers.ValidationError({
                    'data': 'تعداد محصول نمیتواند کمتر از یک باشد',
                })

        return super().to_internal_value(data)

    def create(self, validated_data):
        product = Product.objects.filter(id=validated_data['product'], is_active=True).first()
        if product is not None and product.quantity > 0:
            order, created = Order.objects.get_or_create(is_paid=False, user_id=self.context['request'].user.pk)
            order_detail = order.orderdetail_set.filter(product_id=product.pk, ).first()
            if order_detail is not None:
                order_detail.count += validated_data['count']
                order_detail.save()
                return order_detail
            else:
                final_price = product.final_price
                new_detail = OrderDetail(order_id=order.id, product_id=product.pk, count=validated_data['count'],
                                         final_price=final_price)
                new_detail.save()
                return new_detail
        else:
            raise serializers.ValidationError({
                'data': 'این محصول موجود نمی باشد!',
            })


class OrderSerializer(serializers.ModelSerializer):
    total_price = serializers.SerializerMethodField()
    payment_date = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'payment_date', 'status', 'total_price']

    def get_total_price(self, obj):
        total = 0
        order = obj.pk
        order_detail = OrderDetail.objects.filter(order=order).all()
        for order in order_detail:
            total += order.final_price * order.count
        return total

    def get_payment_date(self, obj):
        date = JalaliDate(obj.payment_date)
        return date.strftime('%Y-%m-%d')


class OrderItemListSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "title",
            "image",
            "id",
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        first_image = obj.product_image.first()
        if first_image:
            return request.build_absolute_uri(first_image.image.url)
        return None


class OrderItemsSerializer(serializers.ModelSerializer):
    product = OrderItemListSerializer(read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = OrderDetail
        fields = ['product', 'count', 'final_price', 'total_price', 'id']

    def get_total_price(self, obj):
        return obj.count * obj.final_price


class CouponSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=50, required=True, )

    # class Meta:
    #     model = Coupon
    #     fields = ['code']

    def to_internal_value(self, data):
        if not data.get('code'):
            raise serializers.ValidationError({
                'data': 'کد نمیتواند خالی باشد',
            })

        return super().to_internal_value(data)

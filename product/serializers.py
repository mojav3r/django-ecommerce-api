from rest_framework import serializers

from product.models import Product, ProductCategory, ProductImage, ProductType, ProductColor, ProductMaterial, \
    ProductTheme


class ProductCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = [
            "title",
            "url_title",
        ]


class ProductTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductType
        fields = [
            "title",
        ]


class ProductColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductColor
        fields = [
            "title",
            "color",
            "id",
        ]


class ProductMaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductMaterial
        fields = [
            "title",
            "id",
        ]


class ProductThemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductTheme
        fields = [
            "title",
            "id",
        ]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = [
            "image",
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.product_image.image.url)


class ProductListSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    discount = serializers.SerializerMethodField(default=False)
    final_price = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField(default=True)

    class Meta:
        model = Product
        fields = [
            "title",
            "image",
            "price",
            "final_price",
            "status",
            "discount",
            "id",
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        first_image = obj.product_image.first()
        if first_image:
            return request.build_absolute_uri(first_image.image.url)
        return None

    def get_final_price(self, obj):
        return obj.final_price

    def get_status(self, obj):
        product_quantity = obj.quantity
        if product_quantity == 0:
            return False
        else:
            return True

    def get_discount(self, obj):
        if obj.final_price != obj.price:
            return True
        return False


class ProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    category = ProductCategorySerializer(many=True)
    type = serializers.SerializerMethodField()
    final_price = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField(default=True)
    discount = serializers.SerializerMethodField(default=False)


    class Meta:
        model = Product
        fields = [
            "title",
            "images",
            "description",
            "price",
            "final_price",
            "category",
            "dimensions",
            "status",
            "discount",
            "type",
            "identifier",
            "id",
        ]

    def get_images(self, obj):
        images = obj.product_image.all()
        ser = ProductImageSerializer(instance=obj.product_image.all(), many=True,
                                     context={'request': self.context.get('request')})
        print(images)
        return ser.data

    def get_final_price(self, obj):
        return obj.final_price

    def get_status(self, obj):
        product_quantity = obj.quantity
        if product_quantity == 0:
            return False
        else:
            return True

    def get_type(self, obj):
        type = obj.type.title
        return type

    def get_discount(self, obj):
        if obj.final_price != obj.price:
            return True
        return False

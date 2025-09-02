from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from product.models import Product, ProductColor, ProductMaterial, ProductTheme
from product.pagination import PostLimitOffsetPagination
from product.serializers import ProductListSerializer, ProductColorSerializer, ProductMaterialSerializer, \
    ProductThemeSerializer, ProductSerializer


@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter(name='title', description='Search in product titles', type=str),
            OpenApiParameter(name='ordering', description='"newest" | "cheapest" | "expensive"', type=str),
            OpenApiParameter(name='color', description='ID of colors like: 1,2', type=str),
            OpenApiParameter(name='material', description='ID of materials like: 1,2', type=str),
            OpenApiParameter(name='status', description='Set TRUE to return existing product', type=bool),
            OpenApiParameter(name='min_price', description='Set int number for minimum price', type=int),
            OpenApiParameter(name='max_price', description='Set int number for maximum price', type=int),
            OpenApiParameter(name='theme', description='ID of themes like: 1,2', type=str),
        ]
    )
)
@extend_schema(tags=['Product API'])
class ProductListView(ListAPIView):
    queryset = Product.objects.filter(is_active=True).all()
    serializer_class = ProductListSerializer
    pagination_class = PostLimitOffsetPagination

    def get_queryset(self):
        queryset = super().get_queryset()

        title = self.request.query_params.get('title', None)
        ordering = self.request.query_params.get('ordering', None)
        colors = self.request.query_params.get('color', None)
        materials = self.request.query_params.get('material', None)
        status = self.request.query_params.get('status', None)
        min_price = self.request.query_params.get('min_price', None)
        max_price = self.request.query_params.get('max_price', None)
        themes = self.request.query_params.get('theme', None)

        if title is not None:
            queryset = queryset.filter(is_active=True, title__contains=title).all()

        if ordering is not None:
            if ordering == 'newest':
                queryset = queryset.order_by('-create_date')

            if ordering == 'cheapest':
                queryset = queryset.order_by('price')

            if ordering == 'expensive':
                queryset = queryset.order_by('-price')

        if colors is not None:
            color_list = [i for i in colors.split(',') if i.strip()]
            queryset = queryset.filter(color__id__in=color_list).distinct()

        if materials is not None:
            material_list = [i for i in materials.split(',') if i.strip()]
            queryset = queryset.filter(material__id__in=material_list).distinct()

        if status is not None and status == 'true':
            queryset = queryset.filter(is_active=True, quantity__gt=0)

        if min_price is not None and max_price is not None:
            queryset = queryset.filter(price__range=(min_price, max_price))

        if min_price is not None and max_price is None:
            queryset = queryset.filter(price__gte=min_price)

        if max_price is not None and min_price is None:
            queryset = queryset.filter(price__lte=max_price)

        if themes is not None:
            theme_list = [i for i in themes.split(',') if i.strip()]
            queryset = queryset.filter(theme__id__in=theme_list).distinct()

        return queryset.distinct()


@extend_schema(tags=['Product API'])
class ProductColorListView(ListAPIView):
    """
    Get list of all product colors
    """
    queryset = ProductColor.objects.all()
    serializer_class = ProductColorSerializer
    # pagination_class = PostLimitOffsetPagination


@extend_schema(tags=['Product API'])
class ProductMaterialListView(ListAPIView):
    """
    Get list of all product materials
    """
    queryset = ProductMaterial.objects.all()
    serializer_class = ProductMaterialSerializer
    # pagination_class = PostLimitOffsetPagination


@extend_schema(tags=['Product API'])
class ProductThemeListView(ListAPIView):
    """
    Get list of all product materials
    """
    queryset = ProductTheme.objects.all()
    serializer_class = ProductThemeSerializer
    # pagination_class = PostLimitOffsetPagination


@extend_schema(tags=['Product API'])
class ProductAPIView(APIView):
    serializer_class = ProductSerializer

    def get(self, request, pk):
        instance = Product.objects.filter(pk=pk, is_active=True)
        if instance.exists():
            instance = Product.objects.get(pk=pk, is_active=True)
            serializer = self.serializer_class(instance=instance, context={'request': request})
            data = serializer.data
            # Product Suggestion based on the instance category
            data.setdefault('more', [])
            category_products = Product.objects.filter(category__in=instance.category.all(), is_active=True,
                                                       quantity__gt=0).exclude(pk=instance.pk)[:3]
            if category_products.exists():
                category_products_serializer = ProductListSerializer(category_products, many=True,
                                                                     context={'request': request})
                data['more'].extend(category_products_serializer.data)

            # Check "more" and if hase less than 3 items, add item to list
            if len(data['more']) < 3:
                count = 3 - len(data['more'])
                # Exclude Ids
                category_article_ids = list(category_products.values_list('id', flat=True))
                ids = category_article_ids
                ids.append(instance.pk)

                remaining_products = Product.objects.filter(is_active=True, quantity__gt=0).exclude(
                    pk__in=ids).order_by('-create_date')[:count]

                remaining_products_serializer = ProductListSerializer(remaining_products, many=True,
                                                                      context={'request': request})
                data['more'].extend(remaining_products_serializer.data)
            
            return Response(data, status=status.HTTP_200_OK)
        else:
            return Response({}, status=status.HTTP_200_OK)

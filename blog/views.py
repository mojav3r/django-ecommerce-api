from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from blog.models import Article, ArticleCategory
from blog.pagination import PostLimitOffsetPagination
from blog.serializers import ArticleListSerializer, ArticleDetailSerializer, \
    ArticleSuggestionSerializer, ArticleCategorySerializer


@extend_schema(tags=['Blog API'])
class ArticleListView(ListAPIView):
    queryset = Article.objects.filter(is_active=True).all()
    serializer_class = ArticleListSerializer
    pagination_class = PostLimitOffsetPagination

    def get_queryset(self):
        cat = self.request.query_params.get('cat')

        if cat:
            queryset = Article.objects.filter(selected_categories__url_title=cat, is_active=True).all()
        else:
            queryset = Article.objects.filter(is_active=True).all()

        return queryset

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        categories = ArticleCategory.objects.filter(is_active=True).all()
        categories_serializer = ArticleCategorySerializer(categories, many=True)
        response.data['categories'] = categories_serializer.data

        cat = self.request.query_params.get('cat')
        if cat:

            q = ArticleCategory.objects.filter(url_title__exact=cat, is_active=True)
            if q.exists():
                q = q.get()
                response.data['page_category'] = {
                    "cat_title": q.title,
                    "cat_description": q.short_description,

                }
                return response
            else:
                return Response({'data': 'دسته بندی یافت نشد'}, status=status.HTTP_404_NOT_FOUND)

        return response


@extend_schema(tags=['Blog API'])
class ArticleDetailView(APIView):
    serializer_class = ArticleDetailSerializer

    def get(self, request, pk):
        instance = Article.objects.filter(pk=pk, is_active=True)
        if instance:
            instance = Article.objects.get(pk=pk, is_active=True)
            serializer = self.serializer_class(instance=instance, context={'request': request})
            data = serializer.data
            # Article Suggestion based on the author
            data.setdefault('more', [])
            author_articles = Article.objects.filter(author=instance.author, is_active=True).exclude(pk=instance.pk)[:3]
            if author_articles.exists():
                author_articles_serializer = ArticleSuggestionSerializer(author_articles, many=True,
                                                                         context={'request': request})
                data['more'].extend(author_articles_serializer.data)

            # Identification of existing IDs
            author_article_ids = list(author_articles.values_list('id', flat=True))
            used_id = author_article_ids
            used_id.append(instance.pk)
            # Article Suggestion based on the categories
            category_articles = Article.objects.filter(selected_categories__in=instance.selected_categories.all(),
                                                       is_active=True).exclude(
                pk__in=used_id)[:3]

            if category_articles.exists():
                category_articles_serializer = ArticleSuggestionSerializer(category_articles, many=True,
                                                                           context={'request': request})
                data['more'].extend(category_articles_serializer.data)

            # Check "more" and if hase less than 6 items, add item to list
            if len(data['more']) < 6:
                count = 6 - len(data['more'])
                # Exclude Ids
                category_article_ids = list(category_articles.values_list('id', flat=True))
                author_article_ids = list(author_articles.values_list('id', flat=True))
                ids = category_article_ids + author_article_ids

                remaining_articles = Article.objects.filter(is_active=True).exclude(pk__in=ids).order_by(
                    '-create_date')[:count]

                remaining_articles_serializer = ArticleSuggestionSerializer(remaining_articles, many=True,
                                                                            context={'request': request})
                data['more'].extend(remaining_articles_serializer.data)

            return Response(data, status=status.HTTP_200_OK)
        else:
            # return Response({'data': 'مقاله ای پیدا نشد'}, status=status.HTTP_404_NOT_FOUND)
            return Response({}, status=status.HTTP_200_OK)


@extend_schema(tags=['Blog API'])
class ArticleLatestView(ListAPIView):
    queryset = Article.objects.filter(is_active=True).all().order_by('-create_date')[:5]
    serializer_class = ArticleSuggestionSerializer

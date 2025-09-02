from rest_framework import serializers

from blog.models import Article, ArticleCategory
from persiantools.jdatetime import JalaliDate


class ArticleCategorySerializer(serializers.ModelSerializer):
    # url = serializers.SerializerMethodField()

    class Meta:
        model = ArticleCategory
        fields = [
            "title",
            "url_title",
        ]

    # def get_url(self, obj):
    #     return obj.get_absolute_url()


class ArticleListSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    selected_categories = ArticleCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Article
        fields = [
            "author",
            "title",
            "image",
            "short_description",
            "selected_categories",
            "id",
        ]

    def get_author(self, obj):
        return obj.get_author()


class ArticleDetailSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    selected_categories = ArticleCategorySerializer(many=True, read_only=True)
    create_date = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            "author",
            "title",
            "text",
            "image",
            "short_description",
            "selected_categories",
            "id",
            "create_date",
        ]

    def get_author(self, obj):
        return obj.get_author()

    def get_create_date(self, obj):
        date = JalaliDate(obj.create_date, locale="fa")
        return date.strftime('%c')

    def get_image(self, obj):
        request = self.context.get('request')
        image_url = obj.image.url
        return request.build_absolute_uri(image_url)


class ArticleSuggestionSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    selected_categories = ArticleCategorySerializer(many=True, read_only=True)
    image = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            "author",
            "title",
            "image",
            "selected_categories",
            "id",
        ]

    def get_author(self, obj):
        return obj.get_author()

    def get_image(self, obj):
        request = self.context.get('request')
        image_url = obj.image.url
        return request.build_absolute_uri(image_url)

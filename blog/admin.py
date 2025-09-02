from django.contrib import admin

from blog import models


class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'is_active', 'create_date']
    list_filter = ['title', 'author', 'selected_categories', 'create_date', 'is_active']

    fieldsets = [
        (None, {"fields": ["title", "image", "selected_categories", "short_description", "text", "is_active"]}),
    ]

    search_fields = ['title', 'author', 'is_active', 'create_date']
    ordering = ['create_date']

    def save_model(self, request, obj: models.Article, form, change):
        if not change or obj.author is None:
            obj.author = request.user
        return super().save_model(request, obj, form, change)


admin.site.register(models.Article, ArticleAdmin)
admin.site.register(models.ArticleCategory)

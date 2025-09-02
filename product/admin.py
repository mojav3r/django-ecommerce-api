from django.contrib import admin

from product import models, forms


class ProductImageInline(admin.TabularInline):
    model = models.ProductImage
    extra = 1
    min_num = 1
    formset = forms.RequiredInlineFormSet


class ProductCategoryAdmin(admin.ModelAdmin):
    search_fields = ['title']


class ProductTypeAdmin(admin.ModelAdmin):
    search_fields = ['title']


class ProductColorAdmin(admin.ModelAdmin):
    search_fields = ['title']


class ProductMaterialAdmin(admin.ModelAdmin):
    search_fields = ['title']


class ProductThemeAdmin(admin.ModelAdmin):
    search_fields = ['title']


class ProductAdmin(admin.ModelAdmin):
    change_form = forms.ProductForm
    add_form = forms.ProductForm

    list_display = ['title', 'price', 'discount', 'quantity', 'is_active', ]
    list_filter = ['title', 'price', 'quantity', 'discount', 'category', 'is_active', 'create_date']

    search_fields = ['title', 'price', 'discount', 'category__title']
    autocomplete_fields = ['category', 'type', 'color', 'material', 'theme']
    ordering = ['create_date']
    inlines = [ProductImageInline, ]

    def get_form(self, request, obj=None, **kwargs):
        if not obj:
            self.form = self.add_form
        else:
            self.form = self.change_form

        return super(ProductAdmin, self).get_form(request, obj, **kwargs)


admin.site.register(models.Product, ProductAdmin)
admin.site.register(models.ProductCategory, ProductCategoryAdmin)
admin.site.register(models.ProductType, ProductTypeAdmin)
admin.site.register(models.ProductColor, ProductColorAdmin)
admin.site.register(models.ProductMaterial, ProductMaterialAdmin)
admin.site.register(models.ProductTheme, ProductThemeAdmin)

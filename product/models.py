import uuid

from colorfield.fields import ColorField
from django.db import models


class ProductCategory(models.Model):
    title = models.CharField(max_length=300, db_index=True, verbose_name="عنوان")
    url_title = models.CharField(max_length=300, verbose_name="url عنوان در")
    is_active = models.BooleanField(default=True, verbose_name='فعال / غیرفعال')

    class Meta:
        verbose_name = 'دسته بندی'
        verbose_name_plural = 'دسته بندی ها'

    def __str__(self):
        return self.title


class ProductType(models.Model):
    title = models.CharField(max_length=300, db_index=True, verbose_name="عنوان")

    class Meta:
        verbose_name = 'نوع محصول'
        verbose_name_plural = 'انواع محصول'

    def __str__(self):
        return self.title


class ProductMaterial(models.Model):
    title = models.CharField(max_length=300, db_index=True, verbose_name="عنوان")

    class Meta:
        verbose_name = 'جنس محصول'
        verbose_name_plural = 'جنس محصولات'

    def __str__(self):
        return self.title


class ProductColor(models.Model):
    color = ColorField(default='#000000', verbose_name='کد رنگی')
    title = models.CharField(max_length=300, db_index=True, verbose_name="عنوان رنگ")

    class Meta:
        verbose_name = 'رنگ محصول'
        verbose_name_plural = 'رنگ محصولات'

    def __str__(self):
        return self.title


class ProductTheme(models.Model):
    title = models.CharField(max_length=300, db_index=True, verbose_name="عنوان")

    class Meta:
        verbose_name = 'تم محصول'
        verbose_name_plural = 'تم محصولات'

    def __str__(self):
        return self.title


class Product(models.Model):
    title = models.CharField(max_length=300, verbose_name='نام محصول')
    category = models.ManyToManyField(ProductCategory, related_name='product_categories',
                                      verbose_name="دسته بندی محصول")
    type = models.ForeignKey(ProductType, on_delete=models.CASCADE, related_name='product_types',
                             verbose_name="نوع محصول", null=True)
    material = models.ForeignKey(ProductMaterial, on_delete=models.CASCADE, related_name='product_materials',
                             verbose_name="جنس محصول", null=True)
    color = models.ManyToManyField(ProductColor, related_name='product_colors', verbose_name='رنگ های محصول')
    theme = models.ManyToManyField(ProductTheme, related_name='product_themes', verbose_name='تم های محصول')
    description = models.TextField(db_index=True, verbose_name="توضیحات اصلی")
    price = models.IntegerField(default=0, verbose_name='قیمت')
    quantity = models.IntegerField(verbose_name='مقدار موجودی محصول', null=True)
    discount = models.IntegerField(default=0, verbose_name='درصد تخفیف')
    dimensions = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True, verbose_name='فعال / غیرفعال')
    create_date = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update_date = models.DateTimeField(auto_now=True, null=True, blank=True)
    identifier = models.CharField(editable=False, max_length=255, unique=True, null=True)

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'

    @property
    def final_price(self):
        discount_amount = (self.discount / 100) * self.price
        final_price = self.price - discount_amount
        return final_price


    def __str__(self):
        return f"{self.title}"

    def save(self, *args, **kwargs):
        if not self.identifier:
            self.identifier = self.uuid_field()
        super().save(*args, **kwargs)

    def uuid_field(self, length=10):
        random_chars = str(uuid.uuid4())[:length]
        return random_chars.replace("-", "").upper()


class ProductImage(models.Model):
    image = models.ImageField(upload_to='images/product/', null=True, blank=True, verbose_name='تصویر محصول')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_image',
                                verbose_name="محصول مربوطه")

    def __str__(self):
        return ""

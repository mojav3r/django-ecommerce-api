from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from account.models import User
from product.models import Product


class Order(models.Model):
    STATUS_CHOICES = (
        ('Success', 'ارسال شده'),
        ('Pending', 'در دست اقدام'),
        ('Canceled', 'لغو شده'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='کاربر')
    is_paid = models.BooleanField(verbose_name='نهایی شده / نهایی نشده')
    payment_date = models.DateField(null=True, blank=True, verbose_name='تاریخ پرداخت')
    discount = models.IntegerField(blank=True, default=0, verbose_name='تخفیف')
    status = models.CharField(max_length=100, choices=STATUS_CHOICES, default=STATUS_CHOICES[1], verbose_name='وضعیت')

    def calculate_amount(self):
        total_amount: int = 0
        if self.is_paid:
            for order_detail in self.orderdetail_set.all():
                total_amount += order_detail.final_price * order_detail.count
            return total_amount
        else:
            for order_detail in self.orderdetail_set.all():
                total_amount += order_detail.product.price * order_detail.count
            return int(total_amount)

    def total_amount(self):
        if self.discount:
            discount_price = (self.discount / 100) * self.calculate_amount()
            return int(self.calculate_amount() - discount_price)

        return int(self.calculate_amount())

    def number_of_products(self):
        products = 0
        for order_detail in self.orderdetail_set.all():
            products += 1
        return products



    def __str__(self):
        if self.is_paid:
            return f'{self.user} - پرداخت شده'
        return f'{self.user} - پرداخت نشده'

    class Meta:
        verbose_name = 'سبد خرید'
        verbose_name_plural = 'سبد های خرید'


class OrderDetail(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='سبد خرید')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='محصول')
    final_price = models.IntegerField(null=True, blank=True, verbose_name='قیمت نهایی تکی محصول')
    count = models.IntegerField(verbose_name='تعداد', validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = 'جزییات سبد خرید'
        verbose_name_plural = 'جزییات سبد های خرید'

    def get_total_price(self):
        return self.count * self.product.price

    def __str__(self):
        return f'{self.product} - {self.order}'

    def save(self, *args, **kwargs):
        self.final_price = self.product.price
        super().save(*args, **kwargs)


class Coupon(models.Model):
    code = models.CharField(max_length=100, unique=True, verbose_name='کد تخفیف')
    used_by = models.ManyToManyField(User, blank=True, verbose_name='استفاده شده توسط')
    valid_from = models.DateTimeField(verbose_name='معتبر از تاریخ')
    valid_to = models.DateTimeField(verbose_name='معتبر تا تاریخ')
    discount = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name='درصد تخفیف')
    active = models.BooleanField(default=True, verbose_name='فعال')

    def __str__(self):
        return self.code

    class Meta:
        verbose_name = 'کد تخفیف'
        verbose_name_plural = 'کد های تخفیف'


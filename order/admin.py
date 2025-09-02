from django.contrib import admin

from . import models


class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'payment_date', 'status', 'is_paid')
    list_filter = ('user', 'payment_date', 'status', 'is_paid',)
    search_fields = ('user', 'payment_date', 'is_paid')


class OrderDetailAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'final_price')
    list_filter = ('order', 'product', 'final_price')
    search_fields = ('order', 'product', 'final_price')
    readonly_fields = ('final_price',)


class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount', 'active')
    list_filter = ('code', 'discount', 'active')
    search_fields = ('code', 'discount', 'active')


admin.site.register(models.Order, OrderAdmin)
admin.site.register(models.OrderDetail, OrderDetailAdmin)
admin.site.register(models.Coupon, CouponAdmin)

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from jalali_date import date2jalali

from .managers import UserManager
from django.db import models

from .validators import validate_phone
from iranian_cities.fields import ProvinceField, CityField


class User(AbstractBaseUser, PermissionsMixin):
    phone = models.CharField(
        max_length=12,
        unique=True,
    )
    email = models.EmailField(
        unique=True,
        blank=True,
        null=True
    )
    first_name = models.CharField(max_length=75, null=True)
    last_name = models.CharField(max_length=75, null=True)
    national_code = models.CharField(max_length=10, null=True, blank=True)
    birth_date = models.DateField(null=True, unique=True)
    foreign_national = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    objects = UserManager()
    USERNAME_FIELD = 'phone'

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربر ها'

    def __str__(self):
        return self.phone

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.is_admin

    def is_superuser(self, app_label):
        "Does the user have permissions to view the app `app_label`?"
        # Simplest possible answer: Yes, always
        return self.is_admin

    def get_birth_date(self):
        if self.birth_date:
            return date2jalali(self.birth_date)

    def save(self, *args, **kwargs):
        if not self.phone:
            if validate_phone(self.phone) is True:
                self.phone = self.phone
                return super().save(*args, **kwargs)
        return super().save(*args, **kwargs)


class BusinessInfo(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر در سایت")
    company_name = models.CharField(max_length=100, verbose_name="نام سازمان", null=True)
    economic_code = models.CharField(max_length=12, verbose_name="کد اقتصادی", unique=True, null=True)
    national_id = models.CharField(max_length=11, verbose_name="شناسه ملی", unique=True, null=True)
    registration_id = models.CharField(max_length=11, verbose_name="شناسه ثبت", unique=True, null=True)
    telephone = models.CharField(max_length=11, verbose_name="شماره تلفن ثابت", unique=True, null=True)
    province = ProvinceField(verbose_name="استان محل سازمان", null=True)

    def __str__(self):
        return self.company_name

    class Meta:
        verbose_name = 'اطلاعات حقوقی'
        verbose_name_plural = 'اطلاعات حقوقی'


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر در سایت", null=True)
    first_name = models.CharField(max_length=75, verbose_name="نام", null=True)
    last_name = models.CharField(max_length=75, verbose_name="نام خانوادگی", null=True)
    email = models.EmailField(verbose_name="ایمیل", null=True)
    company_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="نام شرکت")
    province = ProvinceField(verbose_name="استان", null=True)
    city = CityField(verbose_name="شهر", null=True)
    street_address = models.CharField(max_length=500, verbose_name="آدرس خیابان", null=True)
    postal_code = models.CharField(max_length=10, verbose_name="کد پستی", null=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.province}"

    class Meta:
        verbose_name = 'آدرس'
        verbose_name_plural = 'آدرس ها'


class OtpCode(models.Model):
    phone = models.CharField(
        max_length=12,
        verbose_name='phone',
    )
    code = models.PositiveIntegerField()
    exp_time = models.DateTimeField(db_index=True)

    def __str__(self):
        return f'{self.phone} - {self.code} - {self.exp_time}'

    class Meta:
        verbose_name = 'کد'
        verbose_name_plural = 'کد های یکبار مصرف'

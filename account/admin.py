from django.contrib import admin
from iranian_cities.models import Village, RuralDistrict, District, County
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from account.forms import UserChangeForm, UserCreationForm
from account.models import User, OtpCode, BusinessInfo, Address


class UserAdmin(BaseUserAdmin):
    form = UserChangeForm
    add_form = UserCreationForm

    list_display = ('phone', 'last_name', 'is_admin')
    list_filter = ('phone', 'national_code', 'is_admin',)
    fieldsets = (
        (None, {'fields': (
            'phone', 'email', 'first_name', 'last_name', 'national_code', 'birth_date', 'foreign_national',
            'password')}),
        ('Permissions', {'fields': ('is_active', 'is_admin', 'last_login')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone', 'first_name', 'last_name', 'password1', 'password2', 'is_admin'),
        }),
    )
    search_fields = ['phone']
    ordering = ['phone']
    # filter_horizontal = ()


class BusinessInfoAdmin(admin.ModelAdmin):
    search_fields = ['user', 'province']
    autocomplete_fields = ['user', 'province']


class AddressAdmin(admin.ModelAdmin):
    search_fields = ['province', 'city']
    autocomplete_fields = ['province', 'city']


admin.site.register(BusinessInfo, BusinessInfoAdmin)
admin.site.register(Address, AddressAdmin)
admin.site.register(OtpCode)
admin.site.register(User, UserAdmin)

# Unregister not necessary Iranian Cities Models
admin.site.unregister(Village)
admin.site.unregister(RuralDistrict)
admin.site.unregister(District)
admin.site.unregister(County)

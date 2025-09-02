from django import forms
from django.forms import BaseInlineFormSet

from .models import Product


class ProductForm(forms.ModelForm):
    length = forms.IntegerField(min_value=0, label='طول')
    width = forms.IntegerField(min_value=0, label='عرض')
    height = forms.IntegerField(min_value=0, label='ارتفاع')

    class Meta:
        model = Product
        fields = ["title", "category", "type", "color", "theme", "material", "description", "quantity", "price",
                  "discount", 'length', 'width', 'height', "is_active"]

    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        if self.instance and self.instance.dimensions:
            dimensions = self.instance.dimensions.split('*')
            self.initial['length'] = dimensions[0]
            self.initial['width'] = dimensions[1]
            self.initial['height'] = dimensions[2]
        else:
            self.initial['length'] = 0
            self.initial['width'] = 0
            self.initial['height'] = 0

    def save(self, commit=True):
        product = super().save(commit=False)
        dimensions = f"{self.cleaned_data['length']}*{self.cleaned_data['width']}*{self.cleaned_data['height']}"
        product.dimensions = dimensions
        if commit:
            product.save()
            print(product.dimensions)
        return product


class RequiredInlineFormSet(BaseInlineFormSet):
    """
    Generates an inline formset that is required
    """

    def clean(self):
        super().clean()
        if not self.is_valid():
            return
        if not self.forms or not self.forms[0].cleaned_data or self.forms[0].cleaned_data['image'] is None:
            raise forms.ValidationError('حداقل یک تصویر برای محصول وارد کنید')

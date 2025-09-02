from django import forms
from django.contrib.auth.forms import ReadOnlyPasswordHashField

from account.models import User


class UserCreationForm(forms.ModelForm):
    """A form for creating new users. Includes all the required
    fields, plus a repeated password."""

    password1 = forms.CharField(label='password', widget=forms.PasswordInput())
    password2 = forms.CharField(label='password confirmation', widget=forms.PasswordInput())

    class Meta:
        model = User
        fields = ('phone', 'email', 'first_name', 'last_name', 'national_code', 'birth_date')

    def clean_password2(self):
        # Check that the two password entries match
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2

    def save(self, commit=True):
        # Save the provided password in hashed format
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class UserChangeForm(forms.ModelForm):
    """A form for updating users. Includes all the fields on
    the user, but replaces the password field with admin's
    disabled password hash display field.
    """
    password = ReadOnlyPasswordHashField(
        help_text='you can change your password using <a href=\"../password/\">this form</a>.')

    class Meta:
        model = User
        fields = (
        'phone', 'first_name', 'last_name', 'national_code', 'birth_date', 'foreign_national', 'password', 'is_active',
        'is_admin')

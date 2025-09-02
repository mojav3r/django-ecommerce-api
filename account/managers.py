from django.contrib.auth.base_user import BaseUserManager

from .validators import validate_phone


class UserManager(BaseUserManager):
    def create_user(self, phone, first_name, last_name, password=None):
        """
        Creates and saves a User with the given data.
        """
        if validate_phone(phone) is True:
            user = self.model(
                phone=phone,
                first_name=first_name,
                last_name=last_name,
            )
            user.set_password(password)
            user.save()
            return user
        else:
            raise ValueError("phone number is invalid")

    def create_superuser(self, phone, password=None):
        """
        Creates and saves a superuser with the given data.
        """

        if validate_phone(phone) is True:
            user = self.model(
                phone=phone,
                is_admin=True,
            )
            user.set_password(password)
            user.save()
            return user
        else:
            raise ValueError("phone number is invalid")

import re


def validate_phone(email_or_phone):
    """
    Validates whether the given input is a valid  phone number.
    """
    phone_regex = r'^09\d{9}$'
    if re.match(phone_regex, email_or_phone):
        return True
    else:
        return None

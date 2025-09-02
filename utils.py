from http.client import HTTPException

import requests
import json

from shop_api import settings


def send_otp_code(phone_number, code):
    """
    Send the OTP code to phone number using Faraz SMS API
    """
    try:
        print(phone_number, code)
        url = "https://api2.ippanel.com/api/v1/sms/pattern/normal/send"
        api = settings.SMS_API_KEY

        payload = json.dumps({
            "code": "your-pattern-code",
            "sender": "+983000505",
            "recipient": f'{phone_number}',
            "variable": {
                "verification-code": f'{code}'
            }
        })

        headers = {
            'apikey': api,
            'Content-Type': 'application/json'
        }

        response = requests.request("POST", url, headers=headers, data=payload)
        print(response.text)
    except HTTPException as e:
        print(e)

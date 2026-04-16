import random


def generate_otp():
    return str(random.randint(100000, 999999))


def phone_format(phone):
    phone = phone.strip()
    if phone.startswith("+254"):
        return "0" + phone[4:]
    if phone.startswith("254"):
        return "0" + phone[3:]
    if phone.startswith("01") or phone.startswith("07"):
        return phone
    raise ValueError("Invalid phone format")

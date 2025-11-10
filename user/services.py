import random
import time
from django.core.mail import send_mail


codes = {}


def generate_otp(email):
    code = str(random.randint(100000, 999999))
    expire_time = time.time() + 300  # 5 минут
    codes[email] = (code, expire_time)

    # Отправка на email
    send_mail(
        subject="Ваш код подтверждения",
        message=f"Ваш код подтверждения: {code}",
        from_email=None,
        recipient_list=[email],
    )
    return code


def verify_otp(email, code):
    if email not in codes:
        return False, "Код не найден"

    stored_code, expire = codes[email]
    if time.time() > expire:
        del codes[email]
        return False, "Код истёк"

    if stored_code != code:
        return False, "Неверный код"

    del codes[email]
    return True, "Email подтверждён"

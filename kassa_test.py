import uuid
import asyncio
from datetime import datetime, timedelta
import threading
from yookassa import Configuration, Payment


Configuration.account_id = os.getenv("YOOKASSA_ID", "")
Configuration.secret_key = os.getenv("YOOKASSA_TOKEN", "")



def create_payment_url():
    amount = 250

    payment = Payment.create({
        "amount": {
            "value": str(amount),
            "currency": "RUB"
        },
        "confirmation": {
            "type": "redirect",
            "return_url": "https://www.example.com/return_url"
        },
        "capture": True,
        "description": "Заказ №1"
    }, uuid.uuid4())



    
    # asyncio.create_task(poll_payment(user_id, plan, payment, crud))
    #вот тут надо запустить функцию poll_payment
    return payment.confirmation.confirmation_url


url = create_payment_url()

print(url)
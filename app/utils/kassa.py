import uuid
import asyncio
from datetime import datetime, timedelta
import threading
from yookassa import Configuration, Payment
import os

IS_PROD = os.getenv("IS_PROD", False)
if IS_PROD:
    YOOKASSA_ID = os.getenv("YOOKASSA_ID",1158210)
    YOOKASSA_TOKEN = os.getenv('YOOKASSA_TOKEN', "***REMOVED***")
else:
    YOOKASSA_ID = os.getenv("YOOKASSA_ID",1123694)
    YOOKASSA_TOKEN = os.getenv('YOOKASSA_TOKEN', "***REMOVED***")
    
Configuration.account_id = YOOKASSA_ID
Configuration.secret_key = YOOKASSA_TOKEN


async def poll_payment(user_id, plan, payment, crud):
    p_id = payment.id
    while True:
        payment = Payment.find_one(p_id)
        
        if payment.status == "succeeded":
            print(f"Payment {p_id} succesfull")
            user = crud.get_user_tg(user_id)
            if user.sub_expire is None:
                sub_time = datetime.now() + timedelta(days=30*plan.amount)
            else:
                sub_time = user.sub_expire + timedelta(days=30*plan.amount)

            crud.update_user(user.id, {"sub_id": 2, "sub_expire": sub_time})
            crud.create_payment({"user_id": user.id, "plan_id": plan.id, "value": plan.total_price, "time": datetime.now(), "amount": plan.amount})

            break
        await asyncio.sleep(5)
    


def create_payment_url(user_id, plan, crud):
    amount = plan.total_price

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

    def run_async():
        asyncio.run(poll_payment(user_id, plan, payment, crud))

    thread = threading.Thread(target=run_async)
    thread.daemon = True  # Поток завершится при закрытии программы
    thread.start()

    
    # asyncio.create_task(poll_payment(user_id, plan, payment, crud))
    #вот тут надо запустить функцию poll_payment
    return payment.confirmation.confirmation_url

def delete_payment(p_id):
    try:
        result = Payment.cancel(p_id) 
        return result
    except Exception as e:
        print(e)
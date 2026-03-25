import hashlib

import requests
from flask import Flask, request, redirect
from config.config import *
from lib.db import *

app = Flask(__name__)


async def order_create(price, message_id, user_id, message_text, tarif_id, video="", audio=""):
    json_data_jwt = {
        "user_id": 6,
        "password": '602bf589e468c6e33cd597e6a62045d6'
    }
    r_jwt = requests.post(k_config['Pay_API_DOMAIN'] + "/auth", json=json_data_jwt).json()['access_token']

    json_data = {
        "api_key": k_config['Pay_API_KEY'],
        "amount": price,
        "currency": 'RUB',
        "tag": "telegram"
    }

    headers = {'Authorization': f'Bearer {r_jwt}'}
    try:
        r = requests.post(k_config['Pay_API_DOMAIN'] + "/orders/create", json=json_data, headers=headers).json()
    except:
        r = requests.post(k_config['Pay_API_DOMAIN'] + "/orders/create", json=json_data, headers=headers).json()
    print(r)

    if r['status'] is True:
        MessagesModel.create_message(
            r['order_id'],
            message_id,
            user_id,
            message_text,
            tarif_id,
            video,
            audio
        )

        return r['url']

    return False


@app.route('/callback', methods=['POST'])
def callback():
    order_id = request.json.get('order_id')
    try:
        buyer_email = request.json.get('buyer_email')
    except:
        buyer_email = ''
    amount = request.json.get('amount')
    try:
        user_tag = request.json.get('user_tag')
    except:
        user_tag = ''
    try:
        currency = request.json.get('currency')
    except:
        currency = 'RUB'
    sha1_hash = request.json.get('sha1_hash')

    order = {
        "order_id": order_id,
        "buyer_email": buyer_email,
        "amount": amount,
        "user_tag": user_tag,
        "currency": currency,
    }

    hash = get_hash(order, k_config['Pay_SECRET_KEY'])
    if hash == sha1_hash:
        message = MessagesModel.get_message_order_id(order_id=order_id)
        currect_limit_order = OptionModel.get_option('currect_limit_order')

        MessagesModel.set_field(message['id'], 'pay_status', 0)
        OptionModel.set_option('currect_limit_order', int(currect_limit_order)+1)
        return 'OK', 200
    else:
        return 'Сессия устарела', 400


def get_hash(order, secret_key):
    parameters_string = (f"{order['order_id']}"
                         f"&{order['buyer_email']}"
                         f"&{order['amount']}"
                         f"&{order['user_tag']}"
                         f"&{order['currency']}"
                         f"&{secret_key}")
    hash_object = hashlib.sha1(parameters_string.encode('utf-8'))
    return hash_object.hexdigest()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9455)

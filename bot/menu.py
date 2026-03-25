from aiogram import types
from lib.db import *
from lib.functions import get_texts

def show_b_admins():
    markup = types.InlineKeyboardMarkup(resize_keyboard=True)
    btn1 = types.InlineKeyboardButton('Удалить администратора', callback_data=f'delete_admin')
    btn2 = types.InlineKeyboardButton('Назначить администратора', callback_data=f'add_admin')
    btn3 = types.InlineKeyboardButton('Масимальное число заявок в день(для всех)', callback_data=f'field_max-limit-order')
    btn4 = types.InlineKeyboardButton('Стоимость текстового сообщения', callback_data=f'field_tarif-1')
    btn5 = types.InlineKeyboardButton('Стоимость аудио сообщения', callback_data=f'field_tarif-2')
    btn6 = types.InlineKeyboardButton('Стоимость видео сообщения', callback_data=f'field_tarif-3')
    btn7 = types.InlineKeyboardButton('ID канала', callback_data=f'field_channel-id')
    btn8 = types.InlineKeyboardButton('Текста', callback_data=f'ad_texts')
    btn9 = types.InlineKeyboardButton('Назад', callback_data=f'main')
    return markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8, btn9)


def show_b_texts():
    markup = types.InlineKeyboardMarkup(resize_keyboard=True)
    for key in k_config['texts'].keys():
        val = OptionModel.get_option(key)
        if val:
            val = val
        else:
            val = k_config['texts'][key]
        markup.add(types.InlineKeyboardButton(val, callback_data=f'field_'+key.replace('_', '-')))

    btn9 = types.InlineKeyboardButton('Назад', callback_data=f'admins')
    return markup.add(btn9)


async def show_b_pravila():
    markup = types.InlineKeyboardMarkup(resize_keyboard=True)
    btn9 = types.InlineKeyboardButton('Назад', callback_data=f'main')
    markup.add(btn9)

    return markup


async def show_b_main(user, tarifs):
    markup = types.InlineKeyboardMarkup(resize_keyboard=True)
    btn = types.InlineKeyboardButton(str(await get_texts('tarif_maket_text')).replace('{price}', tarifs[0]), callback_data=f'send_type_text')
    btn2 = types.InlineKeyboardButton(str(await get_texts('tarif_maket_audio')).replace('{price}', tarifs[1]), callback_data=f'send_type_audio')
    btn3 = types.InlineKeyboardButton(str(await get_texts('tarif_maket_video')).replace('{price}', tarifs[2]), callback_data=f'send_type_video')
    markup.add(btn)
    markup.add(btn2)
    markup.add(btn3)

    markup.add(types.InlineKeyboardButton('Правила', callback_data=f'pravila'))

    if user['is_admin'] == 1:
        btn = types.InlineKeyboardButton('Админ-панель', callback_data=f'admins')
        markup.add(btn)

    return markup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, InputMediaPhoto, InputFile
from bot.initialization import bot, dp
from lib.db import *
from aiogram import types
from aiogram.dispatcher.filters import Filter, Command
import asyncio
import re


class BotMessageFilter(Filter):
    """
    Класс фильтрации по тексту сообщения
    """
    def __init__(self, start_text: str):
        self.start_text = start_text

    async def check(self, message: types.Message) -> bool:
        if not message.text == self.start_text:
            return False
        return message.text[1:]


async def build_keyboard(button_val: list = None, keyboard=False):
    if button_val:
        if not keyboard:
            keyboard = InlineKeyboardMarkup(len(button_val))
        keyboard.add(*button_val)
    return keyboard


async def build_keyboard_new(button_list, name_title, name_call, call_f='', type='default', row_width=2, kb=False):
    """
    Собираем клавиатуру для сообщения
    :param button_list: Массив строк
    :param name_title: Название ключа для текста сообщения кнопки
    :param name_call: Название ключа для callback функции
    :param call_f: Значение перед ключем(name_call) для callback функции
    :param type: Тип клавиатуры inline или пусто
    :param row_width: сколько ячеек в одной строке
    :return: Возвращаем собранную клавиатуру для последующей встройки в переменную reply_markup
    """

    row_i = 0
    row_array = list()

    if type == 'inline':
        if not kb:
            kb = types.InlineKeyboardMarkup(row_width=2, resize_keyboard=True)

        for row in button_list:
            row_array.append(types.InlineKeyboardButton(text=str(row[name_title]), callback_data=str(call_f)+str(row[name_call])))

            if row_i == (row_width-1):
                kb = kb.row(*row_array)
                row_array = []
                row_i = -1

            row_i += 1

    else:
        if not kb:
            kb = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)

        for row in button_list:
            row_array.append(types.KeyboardButton(text=str(row[name_title])))

            if row_i == (row_width-1):
                kb = kb.row(*row_array)
                row_array = []
                row_i = -1

            row_i += 1

    if row_i == 1:
        kb = kb.row(*row_array)

    return kb


async def render_message(chat_id, text, reply_markup=None, type='text', dinamic=True, audio=False, video=None, image=False, reply_to_message_id=None):
    """
    Отправляем или заменяем сообщение в зависимости от ситуации
    :param chat_id: id чата
    :param text: текст сообщения
    :param reply_markup: клавиатура для сообщения
    :param type: тип - text, audio, video
    :param dinamic: Заменять/удалять предыдущее сообщение
    :param audio: аудио файл
    :param reply_to_message_id: id сообщения для ответа
    :return: обьект отправленного/измененного сообщения
    """
    user = UserModel.get_user(chat_id)
    last_message_type = user['user_info'].get('last_message_type')

    if dinamic:
        last_message_id = user['user_info'].get('last_message_id')

    mes = {}

    if dinamic is True and last_message_type != type:
        try:
            await bot.delete_message(chat_id, last_message_id)
        except:
            pass

    if type == 'text':
        if last_message_type == type:
            try:
                mes = await bot.edit_message_text(text, chat_id, last_message_id, reply_markup=reply_markup)
            except:
                try:
                    await bot.delete_message(chat_id, last_message_id)
                except:
                    pass
                mes = await bot.send_message(chat_id, text, reply_markup=reply_markup, reply_to_message_id=reply_to_message_id)
        else:
            mes = await bot.send_message(chat_id, text, reply_markup=reply_markup, reply_to_message_id=reply_to_message_id)

    if type == 'audio':
        if reply_markup:
            mes = await bot.send_audio(chat_id, audio, text, reply_markup=reply_markup, reply_to_message_id=reply_to_message_id)
        else:
            mes = await bot.send_audio(chat_id, audio, text, reply_to_message_id=reply_to_message_id)

    if type == 'video':
        mes = await bot.send_video_note(chat_id, InputFile(video))

    if type == 'image':
        if last_message_type == type:
            try:
                mes = await bot.edit_message_media(InputMediaPhoto(image, text), chat_id, last_message_id, reply_markup=reply_markup)
            except:
                try:
                    await bot.delete_message(chat_id, last_message_id)
                except:
                    pass
                mes = await bot.send_photo(chat_id, image, text, reply_markup=reply_markup,
                                           reply_to_message_id=reply_to_message_id)
        else:
            mes = await bot.send_photo(chat_id, image, text, reply_markup=reply_markup,
                                       reply_to_message_id=reply_to_message_id)

    user_info = user['user_info']
    user_info['last_message_id'] = mes.message_id
    user_info['last_message_type'] = type
    UserModel.set_field(user['id'], 'user_info', user_info)

    return mes


async def delete_message(chat_id, message_id):
    """
    Удаляем сообщение
    :param chat_id: id чата
    :param message_id: id сообщения
    :return: Ничего
    """
    try:
        await bot.delete_message(chat_id, message_id)
    except:
        pass


async def get_bot():
    """
    Получаем информацию о боте
    :return: обьект информации о боте
    """
    return await bot.get_me()


async def page_switch_buttons(current_page_num: int, name_call='', all_pages_num=1):
    """
    Генерация кнопок для слайдера в боте
    :return: обьект
    """
    page_buttons = {
        'next_page': InlineKeyboardButton('➡️', callback_data=''),
        'preview_page': InlineKeyboardButton('⬅️', callback_data=''),
        'current_page': InlineKeyboardButton('', callback_data='')
    }
    page_buttons['next_page'].callback_data = name_call+'_'+str(current_page_num + 1)
    page_buttons['preview_page'].callback_data = name_call+'_'+str(current_page_num - 1)
    page_buttons['current_page'].text = f'{current_page_num + 1}/{all_pages_num}'
    page_buttons['current_page'].callback_data = str(current_page_num)
    if current_page_num == 0:
        return [page_buttons['current_page'], page_buttons['next_page']]
    elif current_page_num == all_pages_num - 1:
        return [page_buttons['preview_page'], page_buttons['current_page']]
    else:
        return [page_buttons['preview_page'], page_buttons['current_page'], page_buttons['next_page']]


CLEANR = re.compile('<.*?>')
async def cleanhtml(raw_html):
  cleantext = re.sub(CLEANR, '', raw_html)
  return cleantext


async def get_texts(text_name):
    text_name_check = OptionModel.get_option(text_name)
    if not text_name_check:
        return k_config['texts'][text_name]

    return text_name_check
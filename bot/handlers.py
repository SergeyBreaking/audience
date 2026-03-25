import logging

from .initialization import *
from .menu import *
from .modules.admins import show_admins
from lib.functions import *
from aiogram.types import Message, InputFile, ContentType
import time
from datetime import date as date_datetime
import statistics
from paysystem import order_create

from bot.initialization import dp, bot


@dp.message_handler(CommandStart())
async def cmd_start(message: Message):
    await delete_message(message.chat.id, message.message_id)
    if int(message.chat.id) > 0:
        user = UserModel.get_user(str(message.from_user.id), message.from_user.username)
        tarifs = [OptionModel.get_option('tarif_1'), OptionModel.get_option('tarif_2'), OptionModel.get_option('tarif_3')]

        await render_message(message.chat.id, await get_texts('hello'), reply_markup=await show_b_main(user, tarifs), dinamic=False)
    return


@dp.callback_query_handler(text_startswith='main')
async def main(callback_query: types.CallbackQuery):
    user = UserModel.get_user(str(callback_query.message.chat.id), callback_query.message.from_user.username)
    tarifs = [OptionModel.get_option('tarif_1'), OptionModel.get_option('tarif_2'), OptionModel.get_option('tarif_3')]

    await render_message(callback_query.message.chat.id, await get_texts('hello'), reply_markup=await show_b_main(user, tarifs))
    return


@dp.callback_query_handler(text_startswith='ad_texts')
async def ad_texts(callback_query: types.CallbackQuery):
    user = UserModel.get_user(str(callback_query.message.chat.id), callback_query.message.from_user.username)
    if user['is_admin'] == 1:
        await render_message(callback_query.message.chat.id, 'Выберите текст для изменения', reply_markup=show_b_texts())
    return


@dp.callback_query_handler(text_startswith='pravila')
async def pravila(callback_query: types.CallbackQuery):
    # user = UserModel.get_user(str(callback_query.message.chat.id), callback_query.message.from_user.username)
    # if user['is_admin'] == 1:
    await render_message(callback_query.message.chat.id, await get_texts('pravila'), reply_markup=await show_b_pravila())
    return


@dp.callback_query_handler(text_startswith='field')
async def field(callback_query: types.CallbackQuery):
    user = UserModel.get_user(str(callback_query.message.chat.id), callback_query.message.from_user.username)
    if user['is_admin'] == 1:
        UserModel.set_session(user['id'], 'set'+str(callback_query.data))
        field_name = str(callback_query.data.split('_')[-1])

        text = ''
        if field_name == 'tarif-1' or field_name == 'tarif-2' or field_name == 'tarif-3':
            text = 'Введите стоимость тарифа в рублях'

        if field_name == 'max-limit-order':
            text = 'Масимальное число заявок в день(0 - бесконечно)'

        if field_name == 'channel-id':
            text = 'Введите ID группы telegram'

        try:
            select_var = str(OptionModel.get_option(field_name.replace('-', '_')))
            if select_var == 'False':
                select_var = ''
        except:
            select_var = ''

        if text != '':
            text += '\nТекущее значение:\n' + select_var

        if text == '':
            text = 'Введите новый текст\nТекущий текст:\n' + select_var

        await render_message(str(callback_query.message.chat.id), text)
    return


@dp.callback_query_handler(text_startswith='send_type_')
async def send_type(callback_query: types.CallbackQuery):
    user = UserModel.get_user(str(callback_query.message.chat.id), callback_query.message.from_user.username)
    order_type = str(callback_query.data.split('_')[-1])

    limit_order = OptionModel.get_option('max_limit_order')
    currect_limit_order = OptionModel.get_option('currect_limit_order')
    if int(currect_limit_order) >= int(limit_order):
        await render_message(str(callback_query.message.chat.id), await get_texts('max_limit'))
        return

    order_id = 1
    if order_type == 'video':
        order_id = 3
    if order_type == 'audio':
        order_id = 2
    if order_type == 'text':
        order_id = 1

    UserModel.set_session(user['id'], 'send_text_'+str(order_id))
    text = await get_texts('send_r')

    await render_message(str(callback_query.message.chat.id), text, dinamic=False)
    return


async def create_link(order_link, user):
    if order_link:
        markup = types.InlineKeyboardMarkup(resize_keyboard=True)
        btn = types.InlineKeyboardButton(await get_texts('pay_b'), url=str(order_link))
        markup.add(btn)

        message_from_ok = await render_message(user['user_id'], await get_texts('pay_has'), reply_markup=markup, dinamic=False)
        user['user_info']['message_from_ok'] = message_from_ok.message_id
        UserModel.set_field(user['id'], 'user_info', user['user_info'])
    else:
        await render_message(user['user_id'], await get_texts('error'), dinamic=False)


@dp.message_handler(content_types=["video_note"])
async def download_video_note(message: types.Message):
    user = UserModel.get_user(str(message.from_user.id), message.from_user.username)
    user_session = UserModel.get_field(user['id'], 'user_session')

    channel_id = OptionModel.get_option('channel_id')
    if int(message.chat.id) == int(channel_id):
        try:
            file_id = message.video_note.file_id
            file = await bot.get_file(file_id)
            file_url = "user_videos/send_"+str(message.reply_to_message.message_id)+".mp4"
            await bot.download_file(file.file_path, file_url)

            message_reply = MessagesModel.get_message_reply_message_id(message.reply_to_message.message_id)

            MessagesModel.set_field(message_reply['id'], 'video_receipt', file_url)
            MessagesModel.set_field(message_reply['id'], 'video', str(message.message_id))
            MessagesModel.set_field(message_reply['id'], 'pay_status', 2)
        except Exception as e:
            pass
        return

    if user_session == 'send_video':
        await render_message(message.from_user.id, await get_texts('error_text'), dinamic=False)
        return
        try:
            file_id = message.video_note.file_id
            file = await bot.get_file(file_id)
            file_url = "user_videos/v_"+str(user['user_id'])+".mp4"
            await bot.download_file(file.file_path, file_url)

            order_link = await order_create(
                OptionModel.get_option('tarif_3'),
                message.message_id,
                user['user_id'],
                '',
                video=file_url
            )
            await create_link(order_link, user)

            UserModel.set_session(user['id'], '')
        except Exception as e:
            logging.error(e)
            await render_message(message.from_user.id, await get_texts('error'), dinamic=False)
    """else:
        await render_message(message.from_user.id, 'Пожалуйста выберите тариф "видео" и повторите попытку', dinamic=False)"""

    return


@dp.message_handler(content_types=[ContentType.VOICE])
async def voice_message_handler(message: Message):
    user = UserModel.get_user(str(message.from_user.id), message.from_user.username)
    user_session = UserModel.get_field(user['id'], 'user_session')

    channel_id = OptionModel.get_option('channel_id')
    if int(message.chat.id) == int(channel_id):
        try:
            voice = await message.voice.get_file()
            file_url = "/user_audio/voices/send_"+str(message.reply_to_message.message_id)+".mp3"

            await bot.download_file(voice.file_path, file_url)

            message_reply = MessagesModel.get_message_reply_message_id(message.reply_to_message.message_id)

            MessagesModel.set_field(message_reply['id'], 'audio_receipt', file_url)
            MessagesModel.set_field(message_reply['id'], 'pay_status', 2)
        except Exception as e:
            pass
        return

    if user_session == 'send_audio':
        await render_message(message.from_user.id, await get_texts('error_text'), dinamic=False)
        return
        try:
            voice = await message.voice.get_file()
            file_url = "/user_audio/voices/a_"+str(user['user_id'])+".mp3"

            await bot.download_file(voice.file_path, file_url)

            order_link = await order_create(
                OptionModel.get_option('tarif_2'),
                message.message_id,
                user['user_id'],
                '',
                audio=file_url
            )
            await create_link(order_link, user)

            UserModel.set_session(user['id'], '')
        except Exception as e:
            logging.error(e)
            await render_message(message.from_user.id, await get_texts('error'), dinamic=False)
    """else:
        await render_message(message.from_user.id, 'Пожалуйста выберите тариф "аудио" и повторите попытку', dinamic=False)"""


@dp.message_handler()
async def echo_message(message: Message):
    user = UserModel.get_user(str(message.from_user.id), message.from_user.username)
    user_session = UserModel.get_field(user['id'], 'user_session')

    if int(message.chat.id) > 0:
        if message.text == '/common_help':
            await delete_message(message.chat.id, message.message_id)
            await bot.send_message(str(message.from_user.id), f'Ссылка на группу тех-поддержки: {HELPDESK}')

        if message.text == '/creator':
            await delete_message(message.chat.id, message.message_id)
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton(text="👉 Перейти", url=f'https://t.me/it_revolver'))
            await bot.send_message(str(message.from_user.id), 'Если вы хотите бота с похожим функционалом, свяжитесь со мной по ссылке', reply_markup=markup)

        if user_session == 'f_adminadd':
            await delete_message(message.chat.id, message.message_id)
            if user['is_admin'] == 1:
                UserModel.set_user_admin(message.text)
                UserModel.set_session(user['id'], '')
                await render_message(str(message.from_user.id), 'Админ-панель', reply_markup=show_b_admins())
            return

        if user_session.split('_')[0] == 'setfield':
            await delete_message(message.chat.id, message.message_id)
            if user['is_admin'] == 1:
                if message.text == '':
                    await render_message(str(message.from_user.id), 'Поле не должно быть пустым, отмена изменений', reply_markup=show_b_admins())
                    return

                OptionModel.set_option(user_session.split('_')[1].replace('-', '_'), message.text)
                UserModel.set_session(user['id'], '')
                await render_message(str(message.from_user.id), 'Админ-панель', reply_markup=show_b_admins())
            return

        if user_session.split('_text_')[0] == 'send':
            try:
                order_link = await order_create(
                    OptionModel.get_option('tarif_'+str(user_session.split('send_text_')[1])),
                    message.message_id,
                    user['user_id'],
                    message.text,
                    int(user_session.split('send_text_')[1])
                )
                await create_link(order_link, user)

                UserModel.set_session(user['id'], '')
            except Exception as e:
                logging.error(e)
                await render_message(message.from_user.id, await get_texts('error'), dinamic=False)

    channel_id = OptionModel.get_option('channel_id')
    if int(message.chat.id) == int(channel_id):
        try:
            message_reply = MessagesModel.get_message_reply_message_id(message.reply_to_message.message_id)

            MessagesModel.set_field(message_reply['id'], 'message_text_receipt', message.text)
            MessagesModel.set_field(message_reply['id'], 'pay_status', 2)
        except Exception as e:
            print(e)
            pass

    return
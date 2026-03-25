from ..initialization import *
from ..menu import *


@dp.callback_query_handler(text_startswith='admins')
async def admins(callback_query: types.CallbackQuery):
    user = UserModel.get_user(str(callback_query.message.chat.id))
    if user['is_admin'] == 1:
        await bot.edit_message_text('Админ-панель', callback_query.message.chat.id, callback_query.message.message_id, reply_markup=show_b_admins())
    return


@dp.callback_query_handler(text_startswith='delete_admin')
async def delete_admin(callback_query: types.CallbackQuery):
    user = UserModel.get_user(str(callback_query.message.chat.id))
    if user['is_admin'] == 1:
        await show_admins(user, callback_query.message)
    return


@dp.callback_query_handler(text_startswith='add_admin')
async def add_admin(callback_query: types.CallbackQuery):
    user = UserModel.get_user(str(callback_query.message.chat.id))
    if user['is_admin'] == 1:
        mes = await bot.edit_message_text('Введите ник пользователя(без @)', callback_query.message.chat.id,
                                          callback_query.message.message_id)

        UserModel.set_field(user['id'], 'user_session', 'f_adminadd')
        UserModel.set_field(user['id'], 'last_message_id', mes.message_id)

    return


async def show_admins(user, message):
    users = UserModel.get_users()
    buttons = []
    kb = types.InlineKeyboardMarkup(row_width=2)
    i = 0
    for user in users:
        if user['is_admin'] == 1:
            buttons.append(types.InlineKeyboardButton(text=str(user['name']), callback_data=f'delete_user_' + str(user['id'])))

            if i == 1:
                kb = kb.row(*buttons)
                buttons = []
                i = -1

            i += 1

    if i == 1:
        kb = kb.row(*buttons)

    buttons = []
    buttons.append(types.InlineKeyboardButton(text='Назад', callback_data=f'admins'))
    kb = kb.row(*buttons)

    mes = await bot.edit_message_text('Выберите пользователя для снятия привилегии', message.chat.id,
                                      message.message_id, reply_markup=kb)
    UserModel.set_field(user['id'], 'last_message_id', mes.message_id)
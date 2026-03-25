# Грузим наши библиотеки и конфигурацию
from random import *
import random
import string
from bot.handlers import *
from lib.db import session_scope_spartak_shop, Promocode

async def set_bot_menu(dp: bot):
    await bot.set_my_commands(
        commands=[
            types.BotCommand(command='start', description='🤖 Запуск бота / перезапуск'),
            types.BotCommand(command='common_help', description='Тех-поддержка'),
            types.BotCommand(command='creator', description='👉 хочешь такого бота?'),
        ],
        scope=types.BotCommandScopeAllPrivateChats(type='all_private_chats'),
    )


async def scheduled_orders(wait_for):
  while True:
    await asyncio.sleep(wait_for)

    try:
        messages = MessagesModel.get_messages_process(0)
        for message in messages:
            try:
                """reply_message = False
                if message['video'] != '':
                    reply_message = await bot.send_video_note(
                        k_config['CHANNEL_ID'],
                        video_note=InputFile(message['video'])
                    )
                if message['audio'] != '':
                    reply_message = await bot.send_voice(
                        k_config['CHANNEL_ID'],
                        voice=InputFile(message['audio'])
                    )
    
                if not reply_message:"""

                type_v = 'Текста'
                if message['tarif_id'] == 2:
                    type_v = 'Аудио'
                if message['tarif_id'] == 3:
                    type_v = 'Видео'
                user_name = UserModel.get_user(str(message['user_id']))
                channel_id = OptionModel.get_option('channel_id')
                reply_message = await bot.send_message(
                    channel_id,
                    text=message['message_text'] + '\nНик пользователя: '+user_name['name']+'\nЖдёт ответ в виде: '+type_v
                )

                MessagesModel.set_field(message['id'], 'reply_message_id', reply_message.message_id)
                MessagesModel.set_field(message['id'], 'pay_status', 1)

                user = UserModel.get_user(str(message['user_id']))
                text = await get_texts('pay_success')
                promo_percent = random.randint(5, 20)
                promo_code = 'AUD' + ''.join(random.choices(string.digits, k=10))

                if message['tarif_id'] in [2, 3]:
                    text += f"\n🍀Вот промокод на скидку {promo_percent}% на все тренировки и марафоны в боте @SJBODY_bot\n{promo_code} "
                    with session_scope_spartak_shop() as session_spartak:
                        new_promocode = Promocode(promocode=promo_code, discount=promo_percent,
                                                  uses=1, active_uses=1, t=True, m=True)
                        session_spartak.add(new_promocode)
                        session_spartak.commit()
                try:
                    await bot.edit_message_text(
                        chat_id=message['user_id'],
                        text=text,
                        message_id=user['user_info']['message_from_ok']
                    )
                except:
                    await bot.send_message(
                        message['user_id'],
                        text=text,
                    )

            except Exception as e:
                logging.error(e)
                logging.info("error level 3")
    except Exception as e:
        logging.error(e)
        logging.info("Отвал базы")


async def scheduled_orders_complite(wait_for):
  while True:
    await asyncio.sleep(wait_for)

    try:
        messages = MessagesModel.get_messages_process(2)
        for message in messages:
            try:
                reply_message = False
                if message['video_receipt'] != '':
                    channel_id = OptionModel.get_option('channel_id')

                    try:
                        reply_message = await bot.copy_message(message['user_id'], channel_id, message['video'])
                    except:
                        try:
                            reply_message = await bot.send_video_note(
                                message['user_id'],
                                video_note=InputFile(message['video_receipt']),
                                reply_to_message_id=int(message['message_id'])
                            )
                        except:
                            reply_message = await bot.send_video_note(
                                message['user_id'],
                                video_note=InputFile(message['video_receipt'])
                            )
                if message['audio_receipt'] != '':
                    try:
                        reply_message = await bot.send_voice(
                            message['user_id'],
                            voice=InputFile(message['audio_receipt']),
                            reply_to_message_id=int(message['message_id'])
                        )
                    except:
                        reply_message = await bot.send_voice(
                            message['user_id'],
                            voice=InputFile(message['audio_receipt'])
                        )

                if not reply_message:
                    try:
                        await bot.send_message(
                            message['user_id'],
                            text=message['message_text_receipt'],
                            reply_to_message_id=int(message['message_id'])
                        )
                    except:
                        await bot.send_message(
                            message['user_id'],
                            text=message['message_text_receipt']
                        )

                MessagesModel.set_field(message['id'], 'pay_status', 3)

            except Exception as e:
                logging.error(e)
                logging.info("error level 3")

    except Exception as e:
        logging.error(e)
        logging.info("Отвал базы")


async def refactor_time(wait_for):
  while True:
    await asyncio.sleep(wait_for)
    try:
        OptionModel.set_option('currect_limit_order', 0)
    except Exception as e:
        logging.error(e)
        logging.info("Отвал базы")

loop = asyncio.get_event_loop()
loop.create_task(scheduled_orders(10))

loop = asyncio.get_event_loop()
loop.create_task(scheduled_orders_complite(15))

loop = asyncio.get_event_loop()
loop.create_task(refactor_time(86400))

executor.start_polling(dp, on_startup=set_bot_menu, skip_updates=True)

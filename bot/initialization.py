from config.config import *
from lib.db import *

from aiogram import Bot, Dispatcher, types, executor
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import CommandStart
from aiogram.types import Message, InputFile, InputMedia, InlineQuery, InlineQueryResultArticle, InputTextMessageContent

bot = Bot(token=k_config['BOT_TOKEN'])
dp = Dispatcher(bot)

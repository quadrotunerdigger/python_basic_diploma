import logging

from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from utils.loader import Dispatcher, bot, dp
from utils.logger import log_async_handler


def register_handlers(dp: Dispatcher):
    dp.message.register(start_command_handler)


logging = logging.getLogger(__name__)


@dp.message(Command(commands=["start", "hello-world"]))
@log_async_handler
async def start_command_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик команды /start и /hello-world.

    Очищает состояние FSM, приветствует пользователя и выводит краткую информацию о боте.

    Args:
        message (Message): Объект сообщения от пользователя.
        state (FSMContext): Контекст конечного автомата состояний.
    """
    await state.clear()
    if (
        message.text == "/start"
        or message.text == "/hello-world"
        or message.text.strip().lower() == "привет"
    ):
        bot_info = await bot.get_me()
        bot_name = bot_info.first_name
        await message.reply(
            f"Здравствуйте, {message.from_user.first_name}!\n"
            f"Меня зовут {bot_name}.\n"
            f"Я помогу Вам с поиском фильмов/сериалов\n"
            f"на сайте www.kinopoisk.ru.\n"
            f"Узнать подробнее о моих командах можно в /help.",
            reply_to_message_id=message.message_id,
        )
    else:
        pass


@dp.message(lambda message: message.text and message.text.lower() == "привет")
async def greet_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик входящих сообщений с текстом "привет" (без учёта регистра).

    При получении такого сообщения вызывает функцию start_command_handler,
    передавая ей объект сообщения и контекст конечного автомата состояний (FSM).

    Args:
        message (Message): Объект сообщения от пользователя.
        state (FSMContext): Контекст состояния конечного автомата для данного пользователя.

    Returns:
        None
    """
    await start_command_handler(message, state)

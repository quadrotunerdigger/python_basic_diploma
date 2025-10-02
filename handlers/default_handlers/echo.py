import logging

from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from handlers.default_handlers.help import help_commands_handler
from handlers.default_handlers.start import start_command_handler
from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler


def register_handlers(dp: Dispatcher):
    dp.message.register(echo_command_handler)
    dp.message.register(echo_make_handler)

logging = logging.getLogger(__name__)

@dp.message(Command("echo"))
@log_async_handler
async def echo_command_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик команды /echo.

    При вызове этой команды бот отправляет пользователю сообщение с просьбой ввести текст,
    а затем переводит конечный автомат состояний (FSM) в состояние make_echo для последующего ввода текста.

    Аргументы:
        message (Message): Объект сообщения Telegram от пользователя.
        state (FSMContext): Контекст конечного автомата состояний (FSM), который управляет текущим состоянием диалога.

    Возвращает:
        None
    """
    await message.reply("Введите текст:", reply_to_message_id=message.message_id)
    await state.set_state(MyStates.make_echo)


@dp.message(StateFilter(MyStates.make_echo))
@log_async_handler
async def echo_make_handler(message: Message, state: FSMContext) -> None:
    """
    Асинхронный обработчик сообщений в состоянии make_echo конечного автомата FSM.

    Обрабатывает текстовое сообщение пользователя в состоянии make_echo.
    Если пользователь отправляет команду "/help", перенаправляет запрос к обработчику помощи.
    В противном случае повторяет полученный текст и предлагает ввести следующий или вернуться в /help,
    оставляя состояние make_echo для дальнейшего ввода.

    Args:
        message (Message): Полученное сообщение от пользователя.
        state (FSMContext): Контекст FSM, управляющий состояниями диалога.

    Returns:
        None
    """
    if message.text == "/help":
        await help_commands_handler(message, state)
    if message.text.lstrip().lower() == "привет":
        await start_command_handler(message, state)
    else:
        await message.reply(
            f"{message.text}\nВведите следующий текст\nили вернуться в /help?",
            reply_to_message_id=message.message_id,
        )
        await state.set_state(MyStates.make_echo)

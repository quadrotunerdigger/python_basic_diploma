import logging

from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler


def register_handlers(dp: Dispatcher) -> None:
    dp.message.register(help_commands_handler)


logging = logging.getLogger(__name__)


@dp.message(Command("help"))
@log_async_handler
async def help_commands_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик команды /help.

    При вызове команды /help очищает текущее состояние FSM
    и отправляет пользователю справку со списком доступных команд бота.

    Args:
        message (Message): Объект сообщения Telegram от пользователя.
        state (FSMContext): Контекст конечного автомата состояний (FSM) для текущего пользователя.

    Returns:
        None
    """
    await state.clear()
    await message.reply(
        text=f"Cправка о доступных командах бота:\n"
        f"\t● /echo — повтор введённого текста;\n"
        f"\t● /movie_search — поиск фильма/сериала по названию;\n"
        f"\t● /movie_by_rating — поиск фильмов/сериалов по рейтингу;\n"
        f"\t● /low_budget_movie — поиск фильмов/сериалов с низким бюджетом;\n"
        f"\t● /high_budget_movie — поиск фильмов/сериалов с высоким бюджетом;\n"
        f"\t● /history — просмотр истории запросов и поиска фильма/сериала;\n"
        f"\t● /stop — остановить бот.",
        reply_to_message_id=message.message_id,
        reply_markup=None,
    )

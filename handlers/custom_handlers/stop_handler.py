import logging

from aiogram.filters import Command
from aiogram.types import Message

import utils.loader
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler

logging = logging.getLogger(__name__)


def register_handlers(dp: Dispatcher):
    dp.message.register(stop_commands_handler)


@dp.message(Command("stop"))
@log_async_handler
async def stop_commands_handler(message: Message) -> None:
    """
    Обработчик команды /stop для остановки бота.

    Устанавливает глобальный флаг остановки, отправляет пользователю подтверждение,
    затем инициирует остановку long polling у диспетчера dp.
    Логирует все этапы выполнения команды остановки.

    Args:
        message (Message): Объект входящего сообщения Telegram с командой /stop.

    Returns:
        None
    """

    logging.info(
        f"Пользователь {message.from_user.first_name} вызвал команду остановки бота."
    )

    utils.loader.stop_command = True
    await message.answer("Бот остановлен!")
    logging.info("Остановка polling от Dispatcher dp.")
    await dp.stop_polling()
    logging.info("Polling остановлен успешно.")

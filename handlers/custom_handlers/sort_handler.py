import logging

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler

logging = logging.getLogger(__name__)


def register_handlers(dp: Dispatcher):
    dp.message.register(answer_sort_handler)


@dp.message(StateFilter(MyStates.sort))
@log_async_handler
async def answer_sort_handler(message: Message, state: FSMContext) -> None:
    """
        Обработчик сообщений в состоянии `sort` конечного автомата состояний (FSM) для выбора типа сортировки.

        Обрабатывает команды сортировки:
    /by_rising — сортировка по возрастанию (сохраняет sort=1),
    /by_falling — сортировка по убыванию (сохраняет sort=-1).

        Если введена корректная команда, бот запрашивает ввод количества вариантов и переводит FSM в состояние `amount`.
        При некорректной команде отправляет сообщение с подсказкой.

        Args:
            message (Message): Объект сообщения Telegram от пользователя.
            state (FSMContext): Контекст конечного автомата состояний для данного пользователя.

        Returns:
            None
    """
    logging.info(f"Введена команда сортировки: {message.text}")

    if message.text == "/by_rising" or message.text == "/by_falling":
        if message.text == "/by_rising":
            await state.update_data(sort=1)
            logging.info("Сортировка установлена: по возрастанию")
        elif message.text == "/by_falling":
            await state.update_data(sort=-1)
            logging.info("Сортировка установлена: по убыванию")

        await message.answer("Введите количество выводимых вариантов от 1 до 100:")
        logging.info("Переход в состояние amount (ввод количества вариантов)")
        await state.set_state(MyStates.amount)
    else:
        logging.warning(f"Некорректная команда сортировки: {message.text}")
        await message.answer(
            "Ошибка! Повторите. Сортировать:\n\t● /by_falling — по убыванию;\n\t● /by_rising — по возрастанию."
        )

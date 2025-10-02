from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler


def register_handlers(dp: Dispatcher):
    dp.message.register(answer_name_handler)


@dp.message(StateFilter(MyStates.name))
@log_async_handler
async def answer_name_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик сообщений в состоянии `name` конечного автомата состояний (FSM).

    Сохраняет введённое пользователем название фильма или сериала в данные состояния FSM,
    затем отправляет запрос на ввод жанра и переводит FSM в состояние `genre`.

    Args:
        message (Message): Объект сообщения Telegram от пользователя.
        state (FSMContext): Контекст конечного автомата состояний для данного пользователя.

    Returns:
        None
    """
    await state.update_data(name=message.text)
    await message.answer("Введите жанр (пример: комедия, ужасы, фантастика, ...):")
    await state.set_state(MyStates.genre)

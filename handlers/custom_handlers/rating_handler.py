import logging

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from states.states import MyStates
from loader import Dispatcher, dp
from utils.logger import log_async_handler
from utils.validators import validate_rating, RatingNotANumberError, RatingRangeInvalidError, RatingOutOfRangeError


logging = logging.getLogger(__name__)


def register_handlers(dp: Dispatcher):
    dp.message.register(answer_rating_handler)


@dp.message(StateFilter(MyStates.rating))
@log_async_handler
async def answer_rating_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик сообщений в состоянии `rating` конечного автомата состояний (FSM).

    Валидирует введённый рейтинг пользователя с помощью функции validate_rating.
    При некорректном формате или ошибках валидации отправляет пользователю сообщение с подсказкой и остаётся в текущем состоянии.
    При успешной валидации сохраняет рейтинг в данных FSM, запрашивает ввод жанра и переводит FSM в состояние `genre`.

    Args:
        message (Message): Объект сообщения Telegram от пользователя.
        state (FSMContext): Контекст конечного автомата состояний для данного пользователя.

    Returns:
        None
    """
    try:
        validate_rating(message.text)
    except RatingNotANumberError as exc:
        logging.error(f"RatingNotANumberError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Введённая строка не является числом.\nПовторите ввод согласно примеру."
        )
        return
    except RatingOutOfRangeError as exc:
        logging.error(f"RatingOutOfRangeError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Рейтинг должен быть в диапазоне от 1 до 10.\nПовторите ввод согласно примеру."
        )
        return
    except RatingRangeInvalidError as exc:
        logging.error(f"RatingRangeInvalidError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Начало диапазона не может быть больше конца.\nПовторите ввод согласно примеру."
        )
        return
    except Exception as exc:
        logging.error(f"Непредвиденная ошибка: {exc}", exc_info=False)
        await message.answer(
            "Произошла непредвиденная ошибка!\nПовторите ввод согласно примеру."
        )
        return

    await state.update_data(rating=message.text)
    await message.answer("Введите жанр (пример: комедия, ужасы, фантастика, ...):")
    await state.set_state(MyStates.genre)

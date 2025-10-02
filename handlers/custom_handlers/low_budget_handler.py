import logging

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler
from utils.validators import (LowBudgetFormatError, LowBudgetOutOfRangeError,
                              LowBudgetRangeInvalidError, validate_low_budget)


def register_handlers(dp: Dispatcher):
    dp.message.register(answer_low_budget_movie_handler)


logging = logging.getLogger(__name__)


@dp.message(StateFilter(MyStates.low_budget_movie))
@log_async_handler
async def answer_low_budget_movie_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик сообщений в состоянии `low_budget_movie` конечного автомата состояний (FSM).

    Валидирует введённый бюджет низкобюджетных фильмов/сериалов с помощью функции validate_low_budget.
    При ошибках валидации отправляет пользователю сообщение с подсказкой и остаётся в текущем состоянии.
    При успешной валидации сохраняет бюджет в данных FSM, запрашивает ввод жанра и переводит FSM в состояние `genre`.

    Args:
        message (Message): Объект сообщения Telegram от пользователя.
        state (FSMContext): Контекст конечного автомата состояний для данного пользователя.

    Returns:
        None
    """
    try:
        validate_low_budget(message.text)
    except LowBudgetFormatError as exc:
        logging.error(f"LowBudgetFormatError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Неверный формат бюджета.\nПовторите ввод согласно примеру."
        )
        return
    except LowBudgetOutOfRangeError as exc:
        logging.error(f"LowBudgetOutOfRangeError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Бюджет вне допустимого диапазона.\nПовторите ввод согласно примеру."
        )
        return
    except LowBudgetRangeInvalidError as exc:
        logging.error(f"LowBudgetRangeInvalidError: {exc}", exc_info=False)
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

    await state.update_data(low_budget_movie=message.text)
    await message.answer("Введите жанр (пример: комедия, ужасы, фантастика, ...):")
    await state.set_state(MyStates.genre)

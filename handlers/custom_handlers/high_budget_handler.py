import logging

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler
from utils.validators import (HighBudgetFormatError, HighBudgetOutOfRangeError,
                              HighBudgetRangeInvalidError,
                              validate_high_budget)


def register_handlers(dp: Dispatcher):
    dp.message.register(answer_high_budget_movie_handler)


@dp.message(StateFilter(MyStates.high_budget_movie))
@log_async_handler
async def answer_high_budget_movie_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик сообщений в состоянии `high_budget_movie` конечного автомата состояний (FSM).

    Валидирует введённый бюджет высокобюджетных фильмов/сериалов с помощью функции validate_high_budget.
    При ошибках валидации отправляет пользователю сообщение с подсказкой и остаётся в текущем состоянии.
    При успешной валидации сохраняет бюджет в данных FSM, запрашивает ввод жанра и переводит FSM в состояние `genre`.

    Args:
        message (Message): Объект сообщения Telegram от пользователя.
        state (FSMContext): Контекст конечного автомата состояний для данного пользователя.

    Returns:
        None
    """
    try:
        validate_high_budget(message.text)
    except HighBudgetFormatError as exc:
        logging.error(f"HighBudgetFormatError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Неверный формат бюджета.\nПовторите ввод согласно примеру."
        )
        return
    except HighBudgetOutOfRangeError as exc:
        logging.error(f"HighBudgetOutOfRangeError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Бюджет вне допустимого диапазона.\nПовторите ввод согласно примеру."
        )
        return
    except HighBudgetRangeInvalidError as exc:
        logging.error(f"HighBudgetRangeInvalidError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Начало диапазона не может быть больше конца\nПовторите ввод согласно примеру."
        )
        return
    except Exception as exc:
        logging.error(f"Непредвиденная ошибка: {exc}", exc_info=False)
        await message.answer(
            "Произошла непредвиденная ошибка!\nПовторите ввод согласно примеру."
        )
        return

    await state.update_data(high_budget_movie=message.text)
    await message.answer("Введите жанр (пример: комедия, ужасы, фантастика, ...):")
    await state.set_state(MyStates.genre)

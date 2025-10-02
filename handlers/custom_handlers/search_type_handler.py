from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from handlers.custom_handlers.history_handler import \
    history_date_command_handler
from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler
from utils.utilities import register_date_handlers


def register_handlers(dp: Dispatcher):
    dp.message.register(set_search_type_handler)


@dp.message(
    Command(
        commands=[
            "movie_search",
            "movie_by_rating",
            "low_budget_movie",
            "high_budget_movie",
            "history",
        ]
    )
)
@log_async_handler
async def set_search_type_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик выбора типа поиска пользователем.

    В зависимости от команды пользователя:
    - Очищает состояние и обновляет данные FSM с типом поиска и обнуляет параметры.
    - Запрашивает у пользователя ввод соответствующих параметров:
      название фильма, рейтинг, бюджет низкобюджетных или высокобюджетных фильмов,
      или показывает даты истории поиска для просмотра.
    - Переводит FSM в соответствующее состояние для следующего шага ввода.

    Args:
        message (Message): Объект входящего сообщения от пользователя.
        state (FSMContext): Контекст конечного автомата состояний (FSM) текущего пользователя.

    Returns:
        None
    """
    if message.text == "/movie_search":
        await state.clear()
        await state.update_data(
            type=message.text,
            rating=None,
            low_budget_movie=None,
            high_budget_movie=None,
            sort=None,
            genre=None,
            amount=None,
        )
        await message.answer("Введите название фильма/сериала:")
        await state.set_state(MyStates.name)
    elif message.text == "/movie_by_rating":
        await state.clear()
        await state.update_data(
            type=message.text,
            name=None,
            low_budget_movie=None,
            high_budget_movie=None,
            sort=None,
            genre=None,
            amount=None,
        )
        await message.answer(
            "Введите рейтинг по Кинопоиск (пример: 7, 10, 7.2-10, ...):"
        )
        await state.set_state(MyStates.rating)
    elif message.text == "/low_budget_movie":
        await state.clear()
        await state.update_data(
            type=message.text,
            name=None,
            rating=None,
            high_budget_movie=None,
            sort=None,
            genre=None,
            amount=None,
        )
        await message.answer(
            "Введите бюджет низкобюджетых фильмов/сериалов (пример: 700000, 20000-12000000):"
        )
        await state.set_state(MyStates.low_budget_movie)
    elif message.text == "/high_budget_movie":
        await state.clear()
        await state.update_data(
            type=message.text,
            name=None,
            rating=None,
            low_budget_movie=None,
            sort=None,
            genre=None,
            amount=None,
        )
        await message.answer(
            "Введите бюджет высокобюджетых фильмов/сериалов (пример: 200000000, 12000000-1000000000):"
        )
        await state.set_state(MyStates.high_budget_movie)
    elif message.text == "/history":
        dates_commands, dates_handler = register_date_handlers(
            dp, history_date_command_handler
        )
        if dates_handler:
            await message.answer(
                f"Выберите дату поиска:\n{dates_commands}\nВернуться в /help"
            )
            await state.set_state(MyStates.date)
        else:
            await message.answer("Нет данных за эту дату.\nВернуться в /help")
            await state.clear()

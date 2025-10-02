import logging

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from api.api import (ClientCustomError, ClientRequestError, TimeoutCustomError,
                     fetch_json)
from config_data.config import headers, url_kp
from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler
from utils.validators import clean_text


def register_handlers(dp: Dispatcher):
    dp.message.register(answer_genre_handler)


logging = logging.getLogger(__name__)


@dp.message(StateFilter(MyStates.genre))
@log_async_handler
async def answer_genre_handler(message: Message, state: FSMContext) -> None:
    """
    Обработчик сообщений в состоянии `genre` конечного автомата состояний (FSM).

    Получает жанр, введённый пользователем, очищает текст и запрашивает
    доступные жанры с внешнего API.
    Выполняет проверку наличия введённого жанра в списке доступных.
    При успешной проверке обновляет данные FSM с выбранным жанром и переводит FSM в следующее состояние:
    - либо `amount` для ввода количества вариантов, если не заданы другие параметры,
    - либо `sort` для выбора типа сортировки.
    При ошибках HTTP-запроса или других исключениях отправляет пользователю соответствующее сообщение с ошибкой.

    Args:
        message (Message): Входящее сообщение от пользователя.
        state (FSMContext): Контекст конечного автомата состояний (FSM).

    Returns:
        None
    """
    name_genre = clean_text(message.text)

    url = f"{url_kp}/v1/movie/possible-values-by-field"
    params = {"field": "genres.name"}
    data = await state.get_data()  # Получаем данные из FSM
    data_rating = data.get("rating")
    data_low_budget_movie = data.get("low_budget_movie")
    data_high_budget_movie = data.get("high_budget_movie")

    try:
        found_info = await fetch_json(url, headers, params)

    except ClientRequestError as exc:
        logging.error(f"ClientRequestError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Ошибка HTTP запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
        )
        return

    except ClientCustomError as exc:
        logging.error(f"ClientCustomError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Клиентская ошибка aiohttp.\nПовторно отправляю запрос...\nОстановить бо /stop"
        )
        return

    except TimeoutCustomError as exc:
        logging.error(f"TimeoutCustomError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Таймаут запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
        )
        return

    except Exception as exc:
        logging.error(f"Непредвиденная ошибка: {exc}", exc_info=False)
        await message.answer(
            "Произошла непредвиденная ошибка!\nПовторите ввод согласно примеру."
        )
        return

    genres = [
        genre["name"]
        for genre in found_info
        if isinstance(genre, dict) and "name" in genre
    ]
    logging.info(f"Доступные жанры: {genres}")
    logging.info(f"Пользователь ввёл жанр: {name_genre}")

    if name_genre in genres:
        logging.info("Жанр найден, обновляю состояние и предлагаю следующий ввод")
        await state.update_data(genre=name_genre)
        if (
            data_rating is None
            and data_low_budget_movie is None
            and data_high_budget_movie is None
        ):
            logging.info("Переход в состояние amount (ввод количества вариантов)")
            await message.answer("Введите количество выводимых вариантов от 1 до 100:")
            await state.set_state(MyStates.amount)
        else:
            logging.info("Переход в состояние sort (выбор сортировки)")
            await message.answer(
                "Сортировать:\n\t● /by_falling — по убыванию;\n\t● /by_rising — по возрастанию."
            )
            await state.set_state(MyStates.sort)
    else:
        logging.warning("Введённый жанр не найден в доступных")
        await message.answer("Ошибка! Повторите ввод согласно примеру.")

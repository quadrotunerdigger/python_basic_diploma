import logging
import textwrap
from collections import Counter
from datetime import datetime

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup, Message,
                           URLInputFile)

from api.api import (ClientCustomError, ClientRequestError, TimeoutCustomError,
                     fetch_json)
from config_data.config import headers, url_kp
from database.models import FoundHistory, SearchHistory
from states.states import MyStates
from loader import Dispatcher, dp
from utils.logger import log_async_handler
from utils.utilities import (print_found_history, print_fsm_data,
                             print_search_history)
from utils.validators import (AmountIsNotIntegerError, AmountNotInRangeError,
                              validate_amount)


def register_handlers(dp: Dispatcher):
    dp.message.register(answer_amount_handler)


logging = logging.getLogger(__name__)


@dp.message(StateFilter(MyStates.amount))
@log_async_handler
async def answer_amount_handler(message: Message, state: FSMContext) -> None:
    """
    Асинхронный обработчик входящих сообщений с состоянием `amount`.

    Выполняет валидацию введённого пользователем количества (amount) с помощью функции validate_amount.
    В случае ошибки валидации логирует ошибку и отправляет пользователю соответствующее сообщение с просьбой повторить ввод.
    При успешной валидации обновляет данные состояния конечного автомата (FSM) с новым значением amount,
    получает ранее сохранённые данные состояний и сохраняет историю поиска в базу данных.

    В зависимости от типа поиска (сохранённого в FSM в поле 'type') выполняет запросы к API Кинопоиска с учётом критериев (название, рейтинг, бюджеты, жанр)
    и формирует результаты для отправки пользователю, включая текстовые описания и клавиатуру с ссылками на фильм/сериал.
    Поддерживает обработку и логирование ошибок HTTP запросов и таймаутов.
    По окончании работы выводит истории поиска и найденных фильмов в консоль и очищает состояние FSM.

    Аргументы:
        message (Message): Входящее сообщение от пользователя Telegram.
        state (FSMContext): Контекст конечного автомата состояний с данными пользователя.

    Возвращаемое значение:
        None

    Исключения:
        Исключения валидации обрабатываются и не поднимаются наружу.
    """
    try:
        validate_amount(message.text)
    except AmountIsNotIntegerError as exc:
        logging.error(f"AmountIsNotIntegerError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Введённая строка не является числом.\nПовторите ввод согласно примеру."
        )
        return
    except AmountNotInRangeError as exc:
        logging.error(f"AmountNotInRangeError: {exc}", exc_info=False)
        await message.answer(
            "Ошибка! Число не входит в диапазон от 1 до 100.\nПовторите ввод согласно примеру."
        )
        return

    except Exception as exc:
        logging.error(f"Непредвиденная ошибка: {exc}", exc_info=False)
        await message.answer(
            "Произошла непредвиденная ошибка!\nПовторите ввод согласно примеру."
        )
        return

    await state.update_data(amount=int(message.text))
    data = await state.get_data()  # Получаем данные из FSM

    data_type = data.get("type")
    data_name = data.get("name")
    data_rating = data.get("rating")
    data_low_budget_movie = data.get("low_budget_movie")
    data_high_budget_movie = data.get("high_budget_movie")
    data_sort = data.get("sort")
    data_genre = data.get("genre")
    data_amount = data.get("amount")
    print_fsm_data(data)

    SearchHistory.create(
        search_date=datetime.now(),
        search_type=data_type,
        search_name_movie_or_series=data_name if data_name is not None else "",
        search_rating=data_rating if data_rating is not None else "",
        search_low_budget_movie=(
            data_low_budget_movie if data_low_budget_movie is not None else ""
        ),
        search_high_budget_movie=(
            data_high_budget_movie if data_high_budget_movie is not None else ""
        ),
        search_genre=f"{data_genre}",
        search_amount=data_amount,
    )

    if data_type == "/movie_search":
        # Формируем URL для API-запроса к Kinopoisk для получения списка фильмов по названию.
        url = f"{url_kp}/v1.4/movie/search"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=100 - максимум 100 объектов,
        # query="data_name" - название фильма/сериала
        params = {"page": 1, "limit": 100, "query": data_name}

        try:
            found_info = await fetch_json(url, headers, params)

        except ClientRequestError as exc:
            logging.error(f"ClientRequestError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Ошибка HTTP запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except ClientCustomError as exc:
            logging.error(f"ClientCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Клиентская ошибка aiohttp.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except TimeoutCustomError as exc:
            logging.error(f"TimeoutCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Таймаут запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        matched_movies = []
        # Фильтрация результатов поиска: выбираются только те объекты, у которых жанр совпадает с искомым (data_genre),
        # а также есть постер с полным URL превью
        for item in found_info.get("docs", []):
            genres = [genre["name"].lower() for genre in item.get("genres", [])]
            if data_genre.lower() in genres:
                poster = item.get("poster")
                if poster is not None and poster.get("previewUrl") is not None:
                    if len(matched_movies) < data_amount:
                        matched_movies.append(item)
        # Обработка отфильтрованных фильмов/сериалов для формирования сообщений пользователю
        for inside_info in matched_movies:

            inside_id = inside_info["id"]
            # Определяем тип для формирования корректной URL-ссылки: фильм или сериал
            if (
                inside_info["type"] == "movie"
                or inside_info["type"] == "cartoon"
                or inside_info["type"] == "anime"
            ):
                inside_type = "film"
            elif (
                inside_info["type"] == "tv-series"
                or inside_info["type"] == "animated-series"
            ):
                inside_type = "series"
            else:
                inside_type = None
            inside_name = inside_info["name"]
            # Форматирование описания с ограничением по ширине и длине (обрезка выше 300 символов)
            inside_text_description = textwrap.fill(
                inside_info.get("description") or "отсутствует", width=100
            )
            if (
                inside_text_description is not None
                and len(inside_text_description) > 300
            ):
                inside_description = inside_text_description[:300] + "..."
            else:
                inside_description = inside_text_description or "отсутствует"
            inside_rating_kp = inside_info["rating"]["kp"]
            inside_year = inside_info["year"]
            inside_genre = ", ".join([genre["name"] for genre in inside_info["genres"]])
            inside_age_rating = (
                f"{inside_info.get("ageRating")}+"
                if inside_info.get("ageRating") is not None
                else "отсутствует"
            )

            inside_poster_info = (
                inside_info.get("poster")
                if inside_info.get("poster") is not None
                else "отсутствует"
            )
            inside_poster_url = (
                inside_poster_info.get("previewUrl")
                if isinstance(inside_poster_info, dict)
                and inside_poster_info.get("previewUrl") is not None
                else "отсутствует"
            )

            inside_poster = URLInputFile(inside_poster_url)
            inside_url = f"www.kinopoisk.ru/{inside_type}/{inside_id}/"
            # Сохранение результата поиска в базу данных FoundHistory (часть истории найденных фильмов/сериалов)
            FoundHistory.create(
                found_date=datetime.now(),
                found_id=inside_id,
                found_name_movie_or_series=inside_name,
                found_description_movie_or_series=(
                    (inside_description[:100] + "...")
                    if len(inside_description) > 100
                    else inside_description
                ),
                found_rating=f"{inside_rating_kp}",
                found_year_of_production=(
                    inside_year if inside_year is not None else ""
                ),  # inside_year,
                found_genre=f"{inside_genre}",
                found_age_rating=f"{inside_age_rating}",
                found_poster=inside_poster_url,
                watched_movie=False,
            )
            # Создание Inline клавиатуры с кнопкой "Посмотреть", к которой привязан callback с URL на фильм/сериал
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Посмотреть", callback_data=f"{inside_url}"
                        )
                    ]
                ]
            )
            # Отправка сообщения с постером и описанием, если постер доступен по https
            if inside_poster_url.startswith("https://"):

                await message.answer_photo(
                    photo=inside_poster,
                    caption=f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
            else:
                # Если нет валидного URL постера, отправляется только текстовое сообщение с информацией
                await message.answer(
                    text=f"Постер: {inside_poster_url}\n"
                    f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
        else:
            # Если список результатов пуст, то информируем пользователя, что фильмы/сериалы с таким названием и жанром не найдены
            if not found_info.get("docs", []) or not found_info:
                await message.answer(
                    f'Фильмы/Сериалы с названием "{data_name}" в жанре "{data_genre}" не найдены. Повторите поиск /movie_search или вернитесь в /help'
                )
            else:
                # Иначе даем возможность вернуться в /help
                await message.answer("Вернуться в /help")

    elif data_type == "/movie_by_rating":
        # Формируем URL для API-запроса к Kinopoisk для получения списка фильмов с сортировкой по рейтингу
        url = f"{url_kp}/v1.4/movie"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=100 - максимум 100 объектов,
        # sortField="rating.kp" - сортировка по рейтингу Кинопоиска,
        # sortType=data_sort - направление сортировки (asc или desc),
        # rating.kp - фильтр по рейтингу с учётом диапазона/значения data_rating,
        # genres.name - фильтр по жанру
        params = {
            "page": 1,
            "limit": 100,
            "sortField": "rating.kp",
            "sortType": data_sort,
            "rating.kp": str(data_rating),
            "genres.name": str(data_genre),
        }

        try:
            found_info = await fetch_json(url, headers, params)

        except ClientRequestError as exc:
            logging.error(f"ClientRequestError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Ошибка HTTP запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except ClientCustomError as exc:
            logging.error(f"ClientCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Клиентская ошибка aiohttp.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except TimeoutCustomError as exc:
            logging.error(f"TimeoutCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Таймаут запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return
        # Фильтрация полученных фильмов: учитываем только с непустым названием и с доступным превью постера
        matched_movies = []
        for item in found_info.get("docs", []):
            if item.get("name") is not None:
                poster = item.get("poster")
                if poster is not None and poster.get("previewUrl") is not None:
                    if len(matched_movies) < data_amount:
                        matched_movies.append(item)
        # Обработка отобранных фильмов для формирования отправляемых сообщений
        for inside_info in matched_movies:

            inside_id = inside_info["id"]
            # Определяем тип для формирования корректной URL-ссылки: фильм или сериал
            if (
                inside_info["type"] == "movie"
                or inside_info["type"] == "cartoon"
                or inside_info["type"] == "anime"
            ):
                inside_type = "film"
            elif (
                inside_info["type"] == "tv-series"
                or inside_info["type"] == "animated-series"
            ):
                inside_type = "series"
            else:
                inside_type = None
            inside_name = (
                inside_info.get("name")
                if inside_info.get("name") is not None
                else "отсутствует"
            )
            # Формируем текстовое описание с ограничением по ширине и длине (обрезка после 300 символов)
            inside_text_description = textwrap.fill(
                inside_info.get("description") or "отсутствует", width=100
            )
            if (
                inside_text_description is not None
                and len(inside_text_description) > 300
            ):
                inside_description = inside_text_description[:300] + "..."
            else:
                inside_description = inside_text_description or "отсутствует"
            inside_rating_kp = inside_info["rating"]["kp"]
            inside_year = inside_info["year"]
            inside_genre = ", ".join([genre["name"] for genre in inside_info["genres"]])
            inside_age_rating = (
                f"{inside_info.get("ageRating")}+"
                if inside_info.get("ageRating") is not None
                else "отсутствует"
            )

            inside_poster_info = (
                inside_info.get("poster")
                if inside_info.get("poster") is not None
                else "отсутствует"
            )
            inside_poster_url = (
                inside_poster_info.get("previewUrl")
                if isinstance(inside_poster_info, dict)
                and inside_poster_info.get("previewUrl") is not None
                else "отсутствует"
            )

            inside_poster = URLInputFile(inside_poster_url)
            inside_url = f"www.kinopoisk.ru/{inside_type}/{inside_id}/"
            # Сохранение результата поиска в базу данных FoundHistory (часть истории найденных фильмов/сериалов)
            FoundHistory.create(
                found_date=datetime.now(),
                found_id=inside_id,
                found_name_movie_or_series=inside_name,
                found_description_movie_or_series=(
                    (inside_description[:100] + "...")
                    if len(inside_description) > 100
                    else inside_description
                ),
                found_rating=f"{inside_rating_kp}",
                found_year_of_production=(
                    inside_year if inside_year is not None else ""
                ),  # inside_year,
                found_genre=f"{inside_genre}",
                found_age_rating=f"{inside_age_rating}",
                found_poster=inside_poster_url,
                watched_movie=False,
            )
            # Создание Inline клавиатуры с кнопкой "Посмотреть", к которой привязан callback с URL на фильм/сериал
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Посмотреть", callback_data=f"{inside_url}"
                        )
                    ]
                ]
            )
            # Отправка сообщения с постером и описанием, если постер доступен по https
            if inside_poster_url.startswith("https://"):

                await message.answer_photo(
                    photo=inside_poster,
                    caption=f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
            else:
                # Если нет валидного URL постера, отправляется только текстовое сообщение с информацией
                await message.answer(
                    text=f"Постер: {inside_poster_url}\n"
                    f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
        else:
            # Если список результатов пуст, то информируем пользователя, что фильмы/сериалы с таким названием и жанром не найдены
            if not found_info.get("docs", []) or not found_info:
                await message.answer(
                    f'Фильмы/Сериалы по рейтингу "{data_rating}" в жанре "{data_genre}" не найдены. Повторите поиск /movie_by_rating или вернитесь в /help'
                )
            else:
                # Иначе даем возможность вернуться в /help
                await message.answer("Вернуться в /help")

    elif data_type == "/low_budget_movie":
        # Формируем URL для API-запроса к Kinopoisk для получения фильмов с сортировкой по значению бюджета
        url = f"{url_kp}/v1.4/movie"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=250 - максимум 250 объектов на странице,
        # sortField="budget.value" - сортировка по бюджету,
        # sortType=data_sort - направление сортировки (asc или desc),
        # budget.value - фильтр бюджета, который соответствует data_low_budget_movie (может быть диапазоном),
        # genres.name - фильтр по жанру,
        # selectFields - ограничение возвращаемых полей для оптимизации запроса
        params = {
            "page": 1,
            "limit": 250,
            "sortField": "budget.value",
            "sortType": data_sort,
            "budget.value": str(data_low_budget_movie),
            "genres.name": str(data_genre),
            "selectFields": (
                "id",
                "type",
                "name",
                "description",
                "rating",
                "year",
                "genres",
                "ageRating",
                "poster",
                "budget",
            ),
        }

        try:
            found_info = await fetch_json(url, headers, params)

        except ClientRequestError as exc:
            logging.error(f"ClientRequestError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Ошибка HTTP запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except ClientCustomError as exc:
            logging.error(f"ClientCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Клиентская ошибка aiohttp.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except TimeoutCustomError as exc:
            logging.error(f"TimeoutCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Таймаут запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        # Извлекаем список валют бюджетов из всех найденных фильмов для определения самой распространённой валюты
        currencies = [
            item.get("budget", {}).get("currency")
            for item in found_info.get("docs", [])
            if item.get("budget") and item.get("budget").get("currency")
        ]

        # Определяем наиболее часто встречаемую валюту среди найденных фильмов
        most_common_currency = Counter(currencies).most_common(1)
        if most_common_currency:
            most_common_currency = most_common_currency[0][0]
        else:
            most_common_currency = None

        matched_movies = []
        # Фильтрация результатов поиска: выбираем фильмы, которые соответствуют жанру, имеют название, постер с previewUrl,
        # и бюджет указан в наиболее распространённой валюте
        for item in found_info.get("docs", []):
            genres = [genre["name"].lower() for genre in item.get("genres", [])]
            if data_genre.lower() in genres:
                if item.get("name") is not None:
                    poster = item.get("poster")
                    budget = item.get("budget")
                    if poster is not None and poster.get("previewUrl") is not None:
                        if budget and budget.get("currency") == most_common_currency:
                            if len(matched_movies) < data_amount:
                                matched_movies.append(item)
        # Обработка отфильтрованных фильмов/сериалов для формирования сообщений пользователю
        for inside_info in matched_movies:

            inside_id = inside_info["id"]
            # Определение типа объекта для корректного формирования ссылки
            if (
                inside_info["type"] == "movie"
                or inside_info["type"] == "cartoon"
                or inside_info["type"] == "anime"
            ):
                inside_type = "film"
            elif (
                inside_info["type"] == "tv-series"
                or inside_info["type"] == "animated-series"
            ):
                inside_type = "series"
            else:
                inside_type = None
            inside_name = (
                inside_info.get("name")
                if inside_info.get("name") is not None
                else "отсутствует"
            )
            # Форматирование описания с ограничением по ширине и длине (обрезка выше 300 символов)
            inside_text_description = textwrap.fill(
                inside_info.get("description") or "отсутствует", width=100
            )
            if (
                inside_text_description is not None
                and len(inside_text_description) > 300
            ):
                inside_description = inside_text_description[:300] + "..."
            else:
                inside_description = inside_text_description or "отсутствует"
            inside_rating_kp = inside_info["rating"]["kp"]
            inside_budget = (
                f'{inside_info["budget"]["value"]} {inside_info["budget"]["currency"]}'
            )
            inside_year = inside_info["year"]
            inside_genre = ", ".join([genre["name"] for genre in inside_info["genres"]])
            inside_age_rating = (
                f"{inside_info.get("ageRating")}+"
                if inside_info.get("ageRating") is not None
                else "отсутствует"
            )

            inside_poster_info = (
                inside_info.get("poster")
                if inside_info.get("poster") is not None
                else "отсутствует"
            )
            inside_poster_url = (
                inside_poster_info.get("previewUrl")
                if isinstance(inside_poster_info, dict)
                and inside_poster_info.get("previewUrl") is not None
                else "отсутствует"
            )

            inside_poster = URLInputFile(inside_poster_url)
            inside_url = f"www.kinopoisk.ru/{inside_type}/{inside_id}/"
            # Сохранение результата поиска в базу данных FoundHistory (часть истории найденных фильмов/сериалов)
            FoundHistory.create(
                found_date=datetime.now(),
                found_id=inside_id,
                found_name_movie_or_series=(
                    inside_name if inside_name is not None else ""
                ),
                found_description_movie_or_series=(
                    (inside_description[:100] + "...")
                    if len(inside_description) > 100
                    else inside_description
                ),
                found_rating=f"{inside_rating_kp}",
                found_year_of_production=(
                    inside_year if inside_year is not None else ""
                ),  # inside_year,
                found_genre=f"{inside_genre}",
                found_age_rating=f"{inside_age_rating}",
                found_poster=inside_poster_url,
                watched_movie=False,
            )

            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Посмотреть", callback_data=f"{inside_url}"
                        )
                    ]
                ]
            )
            # Отправка сообщения с постером и описанием, если постер доступен по https
            if inside_poster_url.startswith("https://"):

                await message.answer_photo(
                    photo=inside_poster,
                    caption=f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Бюджет: {inside_budget}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
            else:
                # Если нет валидного URL постера, отправляется только текстовое сообщение с информацией
                await message.answer(
                    text=f"Постер: {inside_poster_url}\n"
                    f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Бюджет: {inside_budget}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
        else:
            # Если список результатов пуст, то информируем пользователя, что фильмы/сериалы с таким названием и жанром не найдены
            if not found_info.get("docs", []) or not found_info:
                await message.answer(
                    f'Фильмы/Сериалы с бюджетом "{data_low_budget_movie}" в жанре "{data_genre}" не найдены. Повторите поиск /low_budget_movie или вернитесь в /help'
                )
            else:
                # Иначе даем возможность вернуться в /help
                await message.answer("Вернуться в /help")

    elif data_type == "/high_budget_movie":
        # Формируем URL для API-запроса к Kinopoisk для получения фильмов с сортировкой по значению бюджет
        url = f"{url_kp}/v1.4/movie"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=250 - максимум 250 объектов на странице,
        # sortField="budget.value" - сортировка по бюджету,
        # sortType=data_sort - направление сортировки (asc или desc),
        # budget.value - фильтр бюджета, равный data_high_budget_movie (может быть диапазоном),
        # genres.name - фильтр по жанру,
        # selectFields - ограничение возвращаемых полей для оптимизации запроса
        params = {
            "page": 1,
            "limit": 250,
            "sortField": "budget.value",
            "sortType": data_sort,
            "budget.value": str(data_high_budget_movie),
            "genres.name": str(data_genre),
            "selectFields": (
                "id",
                "type",
                "name",
                "description",
                "rating",
                "year",
                "genres",
                "ageRating",
                "poster",
                "budget",
            ),
        }

        try:
            found_info = await fetch_json(url, headers, params)

        except ClientRequestError as exc:
            logging.error(f"ClientRequestError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Ошибка HTTP запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except ClientCustomError as exc:
            logging.error(f"ClientCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Клиентская ошибка aiohttp.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        except TimeoutCustomError as exc:
            logging.error(f"TimeoutCustomError: {exc}", exc_info=False)
            await message.answer(
                "Внимание! Таймаут запроса.\nПовторно отправляю запрос...\nОстановить бо /stop"
            )
            return

        # Извлекаем список валют бюджетов всех найденных фильмов для определения самой частой валюты
        currencies = [
            item.get("budget", {}).get("currency")
            for item in found_info.get("docs", [])
            if item.get("budget") and item.get("budget").get("currency")
        ]

        # Определяем наиболее часто встречаемую валюту бюджета
        most_common_currency = Counter(currencies).most_common(1)
        if most_common_currency:
            most_common_currency = most_common_currency[0][0]
        else:
            most_common_currency = None

        matched_movies = []
        # Фильтрация результатов: выбираем фильмы с указанным жанром, названием, постером и бюджетом в наиболее распространённой валюте
        for item in found_info.get("docs", []):
            genres = [genre["name"].lower() for genre in item.get("genres", [])]
            if data_genre.lower() in genres:
                if item.get("name") is not None:
                    poster = item.get("poster")
                    budget = item.get("budget")
                    if poster is not None and poster.get("previewUrl") is not None:
                        if budget and budget.get("currency") == most_common_currency:
                            if len(matched_movies) < data_amount:
                                matched_movies.append(item)
        # Обработка отфильтрованных фильмов/сериалов для формирования сообщений пользователю
        for inside_info in matched_movies:

            inside_id = inside_info["id"]
            # Определение типа объекта для корректного формирования ссылки
            if (
                inside_info["type"] == "movie"
                or inside_info["type"] == "cartoon"
                or inside_info["type"] == "anime"
            ):
                inside_type = "film"
            elif (
                inside_info["type"] == "tv-series"
                or inside_info["type"] == "animated-series"
            ):
                inside_type = "series"
            else:
                inside_type = None
            inside_name = (
                inside_info.get("name")
                if inside_info.get("name") is not None
                else "отсутствует"
            )
            # Форматирование описания с ограничением по ширине и длине (обрезка выше 300 символов)
            inside_text_description = textwrap.fill(
                inside_info.get("description") or "отсутствует", width=100
            )
            if (
                inside_text_description is not None
                and len(inside_text_description) > 300
            ):
                inside_description = inside_text_description[:300] + "..."
            else:
                inside_description = inside_text_description or "отсутствует"
            inside_rating_kp = inside_info["rating"]["kp"]
            inside_budget = (
                f'{inside_info["budget"]["value"]} {inside_info["budget"]["currency"]}'
            )
            inside_year = inside_info["year"]
            inside_genre = ", ".join([genre["name"] for genre in inside_info["genres"]])
            inside_age_rating = (
                f"{inside_info.get("ageRating")}+"
                if inside_info.get("ageRating") is not None
                else "отсутствует"
            )

            inside_poster_info = (
                inside_info.get("poster")
                if inside_info.get("poster") is not None
                else "отсутствует"
            )
            inside_poster_url = (
                inside_poster_info.get("previewUrl")
                if isinstance(inside_poster_info, dict)
                and inside_poster_info.get("previewUrl") is not None
                else "отсутствует"
            )

            inside_poster = URLInputFile(inside_poster_url)
            inside_url = f"www.kinopoisk.ru/{inside_type}/{inside_id}/"
            # Сохранение результата поиска в базу данных FoundHistory (часть истории найденных фильмов/сериалов)
            FoundHistory.create(
                found_date=datetime.now(),
                found_id=inside_id,
                found_name_movie_or_series=(
                    inside_name if inside_name is not None else ""
                ),
                found_description_movie_or_series=(
                    (inside_description[:100] + "...")
                    if len(inside_description) > 100
                    else inside_description
                ),
                found_rating=f"{inside_rating_kp}",
                found_year_of_production=(
                    inside_year if inside_year is not None else ""
                ),  # inside_year,
                found_genre=f"{inside_genre}",
                found_age_rating=f"{inside_age_rating}",
                found_poster=inside_poster_url,
                watched_movie=False,
            )

            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Посмотреть", callback_data=f"{inside_url}"
                        )
                    ]
                ]
            )
            # Отправка сообщения с постером и описанием, если постер доступен по https
            if inside_poster_url.startswith("https://"):

                await message.answer_photo(
                    photo=inside_poster,
                    caption=f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Бюджет: {inside_budget}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
            else:
                # Если нет валидного URL постера, отправляется только текстовое сообщение с информацией
                await message.answer(
                    text=f"Постер: {inside_poster_url}\n"
                    f'Название: "{inside_name} ({inside_year})"\n'
                    f"Описание: {inside_description}\n"
                    f"Рейтинг КП: {inside_rating_kp}\n"
                    f"Бюджет: {inside_budget}\n"
                    f"Год производства: {inside_year}\n"
                    f"Жанр: {inside_genre}\n"
                    f"Возрастной рейтинг: {inside_age_rating}",
                    reply_markup=keyboard,
                )
        else:
            # Если список результатов пуст, то информируем пользователя, что фильмы/сериалы с таким названием и жанром не найдены
            if not found_info.get("docs", []) or not found_info:
                await message.answer(
                    f'Фильмы/Сериалы с бюджетом "{data_high_budget_movie}" в жанре "{data_genre}" не найдены. Повторите поиск /high_budget_movie или вернитесь в /help'
                )
            else:
                # Иначе даем возможность вернуться в /help
                await message.answer("Вернуться в /help")

    print_search_history()
    print_found_history()
    await state.clear()

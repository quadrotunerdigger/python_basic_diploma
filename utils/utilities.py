from typing import Callable, Dict, List

from aiogram import Dispatcher
from aiogram.filters import Command
from prettytable import PrettyTable

from database.models import FoundHistory, SearchHistory


def print_fsm_data(data: Dict[str, object], title: str = "MyStates") -> None:
    """
    Выводит содержимое словаря состояния конечного автомата (FSM) в виде красиво отформатированной таблицы.

    Использует библиотеку PrettyTable для создания таблицы с двумя столбцами: "Поле" и "Значение".
    Позволяет удобно визуализировать текущие данные состояния.

    Args:
        data (Dict[str, object]): Словарь с данными состояний FSM, где ключи — имена полей, значения — их состояния.
        title (str, optional): Заголовок, который выводится перед таблицей. По умолчанию "MyStates".

    Returns:
        None
    """
    table = PrettyTable()
    table.field_names = ["Поле", "Значение"]
    for key, value in data.items():
        table.add_row([key, value])
    print(f"\n{title}:\n{table}")


def print_search_history() -> None:
    """
    Выводит всю историю поисковых запросов из базы данных SearchHistory в виде таблицы.

    Использует PrettyTable для форматированного отображения данных.
    Колонки таблицы соответствуют полям модели SearchHistory:
    дата поиска, название фильма/сериала, тип запроса, рейтинг,
    бюджеты (низкий и высокий), жанр и количество результатов.

    Возвращает None и выводит форматированную таблицу в консоль.
    """
    table = PrettyTable()
    table.field_names = [
        "search_date",
        "search_name_movie_or_series",
        "search_type",
        "search_rating",
        "search_low_budget_movie",
        "search_high_budget_movie",
        "search_genre",
        "search_amount",
    ]
    query = SearchHistory.select()
    for record in query:
        table.add_row(
            [
                record.search_date,
                record.search_name_movie_or_series,
                record.search_type,
                record.search_rating,
                record.search_low_budget_movie,
                record.search_high_budget_movie,
                record.search_genre,
                record.search_amount,
            ]
        )
    print("SearchHistory:")
    print(table)


def print_found_history() -> None:
    """
    Выводит всю историю найденных фильмов и сериалов из базы данных FoundHistory в виде таблицы.

    Использует PrettyTable для форматированного отображения данных с колонками:
    дата и время записи, ID, название, описание (обрезанное до 300 символов),
    рейтинг, год производства, жанр, возрастной рейтинг, ссылка на постер, флаг просмотра.

    Возвращает None и выводит форматированную таблицу в консоль.
    """
    table = PrettyTable()
    table.field_names = [
        "found_date",
        "found_id",
        "found_name_movie_or_series",
        "found_description_movie_or_series",
        "found_rating",
        "found_year_of_production",
        "found_genre",
        "found_age_rating",
        "found_poster",
        "watched_movie",
    ]
    query = FoundHistory.select()
    for record in query:
        table.add_row(
            [
                record.found_date,
                record.found_id,
                record.found_name_movie_or_series,
                (
                    (record.found_description_movie_or_series[:300] + "...")
                    if len(record.found_description_movie_or_series) > 300
                    else record.found_description_movie_or_series
                ),
                record.found_rating,
                record.found_year_of_production,
                record.found_genre,
                record.found_age_rating,
                record.found_poster,
                record.watched_movie,
            ]
        )
    print("FoundHistory:")
    print(table)


def register_date_handlers(current_dp: Dispatcher, history_command_handler: Callable):
    """
    Регистрирует командные обработчики для дат из истории найденных фильмов/сериалов.

    Извлекает уникальные даты из таблицы FoundHistory, формирует для каждой даты
    команду в формате "/YYYY_MM_DD", регистрирует для этих команд переданный обработчик.

    Args:
        current_dp (Dispatcher): Диспетчер aiogram для регистрации обработчиков сообщений.
        history_command_handler (Callable): Функция-обработчик, вызываемая при выполнении команды даты.

    Returns:
        Tuple[str, List[str]]: Кортеж из двух элементов:
            - строка с перечислением команд в формате "- /YYYY_MM_DD\n" для отображения пользователю;
            - список строк с командами (только даты без префикса "- /"), для внутреннего использования.
    """
    current_dates: List[str] = []
    query = FoundHistory.select(FoundHistory.found_date)
    for record in query:
        str_date = record.found_date.strftime("%Y_%m_%d")
        if str_date not in current_dates:
            current_dates.append(str_date)

    uploaded_dates_commands = "".join([f"- /{date}\n" for date in current_dates])

    uploaded_dates_handler: List[str] = []
    lines = uploaded_dates_commands.split("\n")
    for line in lines:
        line = line.strip()
        if line.startswith("- /"):
            date = line[3:]
            if date:
                uploaded_dates_handler.append(date)

    for date_command in uploaded_dates_handler:
        current_dp.message.register(
            history_command_handler, Command(commands=[date_command])
        )

    return uploaded_dates_commands, uploaded_dates_handler

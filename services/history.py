from typing import Callable, List, Tuple

from aiogram import Dispatcher
from aiogram.filters import Command

from database.models import FoundHistory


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

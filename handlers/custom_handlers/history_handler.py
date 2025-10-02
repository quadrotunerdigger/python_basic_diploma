import os
import logging

from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from peewee import fn

from database.models import FoundHistory
from states.states import MyStates
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler

def register_handlers(dp: Dispatcher):
    dp.message.register(history_date_command_handler, StateFilter(MyStates.date))

logging = logging.getLogger(__name__)

@dp.message(StateFilter(MyStates.date))
@log_async_handler
async def history_date_command_handler(message: Message, state: FSMContext):
    """
    Обработчик команды истории поиска фильмов/сериалов по дате.

    Извлекает дату из текста команды, преобразует её в нужный формат,
    затем выполняет запрос в таблицу FoundHistory на выборку записей по дате.
    Создаёт текст отчёта с основными данными по каждому найденному фильму/сериалу.

    Результат сохраняется в локальный текстовый файл,
    а пользователю отправляется первая часть истории (ограниченная длиной)
    с примечанием о сохранённом полном файле и ссылкой для возврата в /history.

    Args:
        message (Message): Объект входящего сообщения Telegram с командой.

    Returns:
        None
    """
    clean_message = message.text.lstrip("/")
    required_date = clean_message.replace("_", "-")
    logging.info(
        f"Пользователь {message.from_user.first_name} запросил историю по дате: {required_date}"
    )

    query = FoundHistory.select().where(
        fn.DATE(FoundHistory.found_date) == required_date
    )
    results = []

    count = 0
    for record in query:
        count += 1
        description = record.found_description_movie_or_series
        description = (
            description[:100] + "..." if len(description) > 100 else description
        )

        logging.debug(
            f"Запись {count}: {record.found_name_movie_or_series} ({record.found_year_of_production}), дата: {record.found_date}"
        )

        results.append(
            f'Дата и время поиска: {record.found_date.strftime("%d.%m.%Y %H:%M:%S")}\n'
            f'Название: "{record.found_name_movie_or_series} ({record.found_year_of_production})"\n'
            f"Описание: {description}\n"
            f"Рейтинг КП: {record.found_rating}\n"
            f"Жанр: {record.found_genre}\n"
            f"Возрастной рейтинг: {record.found_age_rating}\n"
            f"Постер: {record.found_poster}\n"
            f'Статус просмотра: {"смотрели" if record.watched_movie else "не смотрели"}\n'
        )
    logging.info(f"Найдено записей: {count}")

    history_text = "\n".join(results)
    if not history_text:
        await message.answer("История за выбранную дату пуста.\n\nВернуться в /help")
        await state.clear()
        return

    filename = f"found_history_{required_date}.txt"

    # Абсолютный путь к папке database
    current_dir = os.path.abspath(os.path.dirname(__file__))
    # Полный путь к папке utils (два уровня выше + history)
    utils_path = os.path.abspath(os.path.join(current_dir, '..', '..', 'history'))
    # Создаем папку utils, если её нет (на всякий случай)
    os.makedirs(utils_path, exist_ok=True)
    # Путь к файлу базы данных found_history.db в папке utils
    filename_path = os.path.join(utils_path, filename)

    try:
        with open(filename_path, "w", encoding="utf-8") as history_file:
            history_file.write(history_text)
        logging.info(f"История сохранена в файл {filename}")
    except Exception as exc:
        logging.error(f"Ошибка записи файла истории: {exc}", exc_info=True)

    limited_history_text = f'{history_text[:3099]} ...\n\nПримечание. Подробная история поиска\nприведена в файле "{filename}"\n\nВернуться в /history'
    await message.answer(limited_history_text, disable_web_page_preview=True)
    await state.clear()

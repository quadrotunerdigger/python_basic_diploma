import logging
import re

from aiogram.types import CallbackQuery, LinkPreviewOptions

from database.models import FoundHistory
from utils.loader import Dispatcher, dp
from utils.logger import log_async_handler
from utils.utilities import print_found_history, print_search_history


def register_handlers(dp: Dispatcher):
    dp.callback_query.register(process_watched_callback)

logging = logging.getLogger(__name__)


@dp.callback_query(lambda c: c.data and c.data.startswith("www.kinopoisk.ru/"))
@log_async_handler
async def process_watched_callback(callback_query: CallbackQuery) -> None:
    """
    Обработчик callback-запросов с данными, начинающимися с "www.kinopoisk.ru/".

    Парсит URL из callback_data, извлекает тип и идентификатор фильма/сериала,
    обновляет запись FoundHistory, устанавливая watched_movie=True для данного ID.
    Отправляет пользователю сообщение с активной ссылкой на страницу фильма/сериала.
    Также отправляет подсказку для возврата в справку /help.

    Args:
        callback_query (CallbackQuery): Объект callback-запроса из Telegram.

    Returns:
        None
    """
    logging.info(
        f"Получен callback с данными: {callback_query.data}, от пользователя: {callback_query.from_user.first_name}"
    )

    pattern = r"www\.kinopoisk\.ru/([^/]+)/([^/]+)/"
    match = re.search(pattern, callback_query.data)
    if not match:
        logging.warning(
            f"Callback data не соответствует паттерну: {callback_query.data}"
        )
        await callback_query.answer("Некорректные данные callback", show_alert=True)
        return

    inside_type = match.group(1)
    inside_id = match.group(2)

    logging.info(
        f"Обновление watched_movie=True для id: {inside_id}, тип: {inside_type}"
    )

    write_read_found_history = FoundHistory.update(watched_movie=True).where(
        FoundHistory.found_id == inside_id
    )
    updated_count = write_read_found_history.execute()
    logging.info(f"Обновлено записей: {updated_count}")

    url = f"https://{callback_query.data}"

    await callback_query.message.answer(
        text=f"Перейдите по ссылке: {url}",
        disable_web_page_preview=False,
        link_preview_options=LinkPreviewOptions(
            url=url, is_disabled=False, show_above_text=False
        ),
    )
    logging.info(f"Отправлено сообщение с ссылкой: {url}")

    await callback_query.message.answer("Вернуться в /help")

    print_search_history()
    print_found_history()

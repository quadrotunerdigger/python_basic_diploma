import os
import loader
from config_data.config import DATE_TIME_FORMAT
from database.db import create_connect_models
from handlers.custom_handlers import (amount_handler, genre_handler,
                                      high_budget_handler, history_handler,
                                      low_budget_handler, name_handler,
                                      rating_handler, search_type_handler,
                                      sort_handler, stop_handler)
from handlers.custom_handlers.history_handler import \
    history_date_command_handler
from handlers.default_handlers import echo, help, start
from loader import Dispatcher, bot, dp
from utils.utilities import register_date_handlers


# Функция регистрации всех обработчиков (импортированные из handlers)
def register_handlers(dp: Dispatcher) -> None:
    start.register_handlers(dp)
    echo.register_handlers(dp)
    help.register_handlers(dp)
    search_type_handler.register_handlers(dp)
    name_handler.register_handlers(dp)
    genre_handler.register_handlers(dp)
    amount_handler.register_handlers(dp)
    rating_handler.register_handlers(dp)
    low_budget_handler.register_handlers(dp)
    high_budget_handler.register_handlers(dp)
    sort_handler.register_handlers(dp)
    history_handler.register_handlers(dp)
    stop_handler.register_handlers(dp)

    from handlers.custom_handlers import callback_handler
    dp.callback_query.register(callback_handler.process_watched_callback)



async def main() -> None:
    """
    Главная асинхронная функция запуска бота.

    Устанавливает соединения и модели с БД,
    запускает асинхронный поллинг обновлений Telegram.
    Регестрирует обработчики дат для истории поиска.
    Обрабатывает корректное завершение и завершает сессию бота.

    В случае остановки по /stop команде выводит соответствующее сообщение.

    Returns:
        None
    """

    create_connect_models()
    register_handlers(dp)
    # Функция для создания и подключения моделей базы данных,
    # подготавливает ORM и схемы для хранения данных во время работы бота.

    print("Запуск асинхронного телеграм бота.")
    try:
        await dp.start_polling(bot)
        # Запускает бесконечный цикл long polling для получения обновлений от Telegram.
        # Обработчики событий и команд начинают работать, бот становится активен.
        register_date_handlers(dp, history_date_command_handler)
        # Регистрирует обработчики команды истории поиска по дате.
    except (KeyboardInterrupt, asyncio.exceptions.CancelledError):
        logging.info(f"Бот остановлен вручную")
        print("\nБот остановлен вручную.")
    finally:
        await bot.session.close()

        if loader.stop_command:
            print('\nБот остановлен по команде "/stop" из чата.')
            logging.info('Бот остановлен по команде "/stop" из чата.')


if __name__ == "__main__":
    import asyncio
    import logging

    # Абсолютный путь к папке utils
    current_dir = os.path.abspath(os.path.dirname(__file__))
    # Полный путь к папке utils (на уровне utils)
    logs_path = os.path.abspath(os.path.join(current_dir, 'utils', 'logs'))
    # Создаем папку logs, если её нет (на всякий случай)
    os.makedirs(logs_path, exist_ok=True)
    # Путь к файлу логов logs.log в папке logs
    filename_path = os.path.join(logs_path, 'logs.log')

    logging.basicConfig(
        filename=filename_path,
        filemode="a",
        encoding="utf-8",
        datefmt=DATE_TIME_FORMAT,
        format="%(asctime)s - %(levelname)s - %(message)s",
        level=logging.INFO,
        force=True,
    )
    asyncio.run(main())
    # Настройка логгирования и запуск основной корутинной функции main через asyncio.run.

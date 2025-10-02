import functools
import logging
from typing import Callable


def log_async_handler(func: Callable) -> Callable:
    """
    Декоратор для асинхронных функций-обработчиков, добавляющий логирование начала,
    успешного завершения и ошибок выполнения.

    Использует functools.wraps для сохранения метаданных оригинальной функции.
    Логирует имя функции и её аргументы при запуске, а также успешное завершение.
    В случае исключения логирует ошибку с трассировкой и повторно выбрасывает исключение.

    Args:
        func (Callable): Асинхронная функция-обработчик, которую нужно обернуть.

    Returns:
        Callable: Обернутая асинхронная функция с добавленным логированием.
    """

    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        handler_name = func.__name__
        logging.info(f"Запуск хэндлера: {handler_name}, args: {args}, kwargs: {kwargs}")
        try:
            result = await func(*args, **kwargs)
            logging.info(f"Хэндлер {handler_name} успешно завершён")
            return result
        except Exception as exc:
            logging.error(f"Ошибка в хэндлере {handler_name}: {exc}", exc_info=True)
            raise

    return wrapper

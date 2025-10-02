import asyncio
from typing import Any, Dict

import aiohttp


class ClientRequestError(aiohttp.ClientResponseError):
    """
    Исключение, унаследованное от ClientResponseError библиотеки aiohttp.

    Используется для обработки ошибок HTTP-ответов при выполнении запросов.
    При инициализации принимает параметры запроса, историю запросов и сообщение об ошибке
    и передаёт их в базовый класс.
    """

    def __init__(self, request_info, history=None, message=None):
        super().__init__(request_info=request_info, history=history, message=message)


class ClientCustomError(aiohttp.ClientError):
    """
    Кастомное исключение, расширяющее базовое исключение aiohttp.ClientError.

    Используется для генерации специфичных клиентских ошибок,
    передаёт только сообщение в базовый класс.

    Args:
        message (Optional[str]): Сообщение об ошибке (по умолчанию None).
    """

    def __init__(self, message: str = None):
        super().__init__(message)


class TimeoutCustomError(asyncio.TimeoutError):
    """
    Кастомное исключение таймаута, наследованное от asyncio.TimeoutError.

    Используется для обозначения ошибок таймаута с возможностью передачи сообщения.

    Args:
        message (Optional[str]): Сообщение об ошибке таймаута (по умолчанию None).
    """

    def __init__(self, message: str = None):
        super().__init__(message)


async def fetch_json(
    url: str, current_headers: Dict[str, str], current_params: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Асинхронно выполняет HTTP GET запрос и возвращает JSON ответ.

    Args:
        url (str): URL-адрес для запроса.
        current_headers (Dict[str, str]): Заголовки HTTP-запроса.
        current_params (Dict[str, Any]): Параметры запроса.

    Raises:
        ClientRequestError: Ошибка HTTP-запроса (код ответа не 200).
        ClientCustomError: Общая ошибка клиента aiohttp.
        TimeoutCustomError: Ошибка таймаута запроса.

    Returns:
        Dict[str, Any]: Ответ в формате JSON.
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url, headers=current_headers, params=current_params
            ) as response:
                response.raise_for_status()
                return await response.json()
    except aiohttp.ClientResponseError as exc:
        raise ClientRequestError(
            message="Ошибка: ошибка HTTP запроса",
            request_info=exc.request_info,
            history=exc.history,
        )
    except aiohttp.ClientError:
        raise ClientCustomError(message="Ошибка: клиентская ошибка aiohttp")
    except asyncio.TimeoutError:
        raise TimeoutCustomError(message="Ошибка: таймаут запроса")

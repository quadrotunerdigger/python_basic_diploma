import asyncio
import re

import aiohttp


class AmountIsNotIntegerError(Exception):
    """Исключение вызывается, если переданное значение amount не является целым числом."""

    pass


class AmountNotInRangeError(Exception):
    """Исключение вызывается, если значение amount вне допустимого диапазона (1-100)."""

    pass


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


class RatingNotANumberError(ValueError):
    """Пользовательская ошибка для случая, когда рейтинг не является числом."""

    pass


class RatingOutOfRangeError(ValueError):
    """Ошибка при выходе введённого рейтинга за допустимый диапазон."""

    pass


class RatingRangeInvalidError(ValueError):
    """Исключение для случая некорректного диапазона рейтинга."""

    pass


class LowBudgetFormatError(ValueError):
    """Ошибка формата для ввода бюджета низкобюджетных фильмов/сериалов."""

    pass


class LowBudgetOutOfRangeError(ValueError):
    """Ошибка выхода значения бюджета низкобюджетных фильмов за допустимый диапазон."""

    pass


class LowBudgetRangeInvalidError(ValueError):
    """Исключение для некорректного диапазона бюджета низкобюджетных фильмов."""

    pass


class HighBudgetFormatError(ValueError):
    """Ошибка формата ввода бюджета высокобюджетных фильмов."""

    pass


class HighBudgetOutOfRangeError(ValueError):
    """Исключение при выходе значения бюджета высокобюджетных фильмов за допустимый диапазон."""

    pass


class HighBudgetRangeInvalidError(ValueError):
    """Ошибка некорректного диапазона бюджета высокобюджетных фильмов."""

    pass


def validate_rating(rating: str) -> bool:
    """
    Проверяет корректность введённого рейтинга фильма или сериала.

    Рейтинг может быть:
    - одиночным числом с плавающей точкой (например, "7", "8.5"),
      которое должно быть в диапазоне от 1 до 10 включительно;
    - диапазоном в формате "начало-конец" (например, "7-9.5"),
      где начало и конец — числа от 1 до 10, причём начало не может быть больше конца.

    При некорректном формате или выходе за границы диапазона возбуждаются специальные исключения.

    Args:
        rating (str): Строка с рейтингом или диапазоном рейтингов.

    Raises:
        RatingNotANumberError: Если рейтинг не число и не диапазон чисел.
        RatingOutOfRangeError: Если рейтинг числовой, но за пределами 1-10.
        RatingRangeInvalidError: Если начальное значение диапазона больше конечного.

    Returns:
        bool: True, если проверка прошла успешно.
    """
    range_pattern = r"^(\d+(\.\d+)?)-(\d+(\.\d+)?)$"
    number_pattern = r"^\d+(\.\d+)?$"

    if re.match(number_pattern, rating):
        try:
            num = float(rating)
        except ValueError:
            raise RatingNotANumberError(f"Рейтинг не является числом: {rating}")
        if not (1 <= num <= 10):
            raise RatingOutOfRangeError(f"Рейтинг {num} вне диапазона от 1 до 10")
        return True

    match = re.match(range_pattern, rating)
    if match:
        start = float(match.group(1))
        end = float(match.group(3))
        if start > end:
            raise RatingRangeInvalidError(
                f"Начало диапазона {start} больше конца {end}"
            )
        if not (1 <= start <= end <= 10):
            raise RatingOutOfRangeError(
                f"Диапазон {start}-{end} вне допустимого интервала 1-10"
            )
        return True

    raise RatingNotANumberError(
        f"Рейтинг не соответствует формату числа или диапазона: {rating}"
    )


def validate_low_budget(budget: str) -> bool:
    """
    Проверяет корректность формата и диапазона бюджета для низкобюджетных фильмов или сериалов.

    Бюджет может быть представлен как одиночное число или как диапазон через дефис,
    где допустимый диапазон чисел: от 20000 до 12000000 (включительно).

    Args:
        budget (str): Входная строка с бюджетом или бюджетным диапазоном (пример: "700000", "20000-12000000").

    Raises:
        LowBudgetFormatError: Если строка не соответствует нужному формату числа или диапазона.
        LowBudgetRangeInvalidError: Если начальное значение диапазона больше конечного.
        LowBudgetOutOfRangeError: Если бюджет или диапазон выходят за допустимые пределы.

    Returns:
        bool: True, если бюджет валиден и находится в допустимом диапазоне.
    """
    pattern = r"^(\d+(\.\d+)?)(-(\d+(\.\d+)?))?$"

    match = re.match(pattern, budget)
    if not match:
        raise LowBudgetFormatError(f"Неверный формат бюджета: {budget}")

    start = float(match.group(1))
    if match.group(3):  # диапазон
        end = float(match.group(4))
        if start > end:
            raise LowBudgetRangeInvalidError(
                f"Начало диапазона {start} больше конца {end}"
            )
        if not (20000 <= start <= end <= 12000000):
            raise LowBudgetOutOfRangeError(
                f"Диапазон бюджета {start}-{end} вне допустимого интервала 20000-12000000"
            )
    else:  # одиночное число
        if not (20000 <= start <= 12000000):
            raise LowBudgetOutOfRangeError(
                f"Бюджет {start} вне диапазона 20000-12000000"
            )

    return True


def validate_high_budget(budget: str) -> bool:
    """
    Проверяет корректность формата и диапазона бюджета для высокобюджетных фильмов или сериалов.

    Бюджет может быть представлен как одиночное число или как диапазон через дефис,
    где допустимый диапазон чисел: от 12,000,000 до 1,000,000,000 (включительно).

    Args:
        budget (str): Входная строка с бюджетом или бюджетным диапазоном
                      (пример: "20000000", "12000000-1000000000").

    Raises:
        HighBudgetFormatError: Если строка не соответствует нужному формату числа или диапазона.
        HighBudgetRangeInvalidError: Если начальное значение диапазона больше конечного.
        HighBudgetOutOfRangeError: Если бюджет или диапазон выходят за допустимые пределы.

    Returns:
        bool: True, если бюджет валиден и находится в допустимом диапазоне.
    """
    pattern = r"^(\d+(\.\d+)?)(-(\d+(\.\d+)?))?$"

    match = re.match(pattern, budget)
    if not match:
        raise HighBudgetFormatError(f"Неверный формат бюджета: {budget}")

    start = float(match.group(1))
    if match.group(3):  # диапазон
        end = float(match.group(4))
        if start > end:
            raise HighBudgetRangeInvalidError(
                f"Начало диапазона {start} больше конца {end}"
            )
        if not (12000000 <= start <= end <= 1000000000):
            raise HighBudgetOutOfRangeError(
                f"Диапазон бюджета {start}-{end} вне допустимого интервала 12000000-1000000000"
            )
    else:  # одиночное число
        if not (12000000 <= start <= 1000000000):
            raise HighBudgetOutOfRangeError(
                f"Бюджет {start} вне диапазона 12000000-1000000000"
            )

    return True


def validate_amount(number: str) -> None:
    """
    Проверяет, что входное значение amount является целым числом в диапазоне от 1 до 100 включительно.

    Выполняет преобразование строки в целое число и проверяет диапазон.
    В случае ошибки преобразования или выхода за пределы диапазона возбуждаются соответствующие исключения.

    Args:
        number (str): Строковое значение, представляющее количество.

    Raises:
        AmountIsNotIntegerError: Если значение не может быть преобразовано в целое число.
        AmountNotInRangeError: Если число не входит в диапазон от 1 до 100.
    """
    try:
        number = int(number)
    except ValueError:
        raise AmountIsNotIntegerError(
            f"Ошибка: amount не является числом. Значение: amount = {number}"
        )
    if number not in range(1, 100 + 1):
        raise AmountNotInRangeError(
            f"Ошибка: amount не входит в диапазон от 1 до 100. Значение: amount = {number}"
        )


def clean_text(title: str) -> str:
    """
    Очищает входную строку от специальных символов, оставляя буквы латиницы, кириллицы, цифры, пробел, дефис и двоеточие,
    приводит к нижнему регистру.

    Args:
        title (str): Исходная строка для очистки.

    Returns:
        str: Очищенная и приведённая к нижнему регистру строка.
    """
    cleaned = re.sub(r"[^a-zA-Zа-яА-ЯёЁ0-9\s\-:]", "", title)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned.lower()

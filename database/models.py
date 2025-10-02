import os
from peewee import (BooleanField, CharField, DateTimeField, IntegerField,
                    Model, SqliteDatabase, TextField)

# Абсолютный путь к папке database
current_dir = os.path.abspath(os.path.dirname(__file__))
# Путь к файлу базы данных found_history.db в папке utils
DB_PATH = os.path.join(current_dir, 'found_history.db')

# Инициализация подключения к базе данных SQLite
db: SqliteDatabase = SqliteDatabase(DB_PATH)


class BaseModel(Model):
    """
    Базовый класс модели для работы с базой данных.

    Связывает модели с базой данных через Meta-класс.
    """

    class Meta:
        database = db


class SearchHistory(BaseModel):
    """
    Модель для хранения истории поисковых запросов пользователя.

    Атрибуты:
        search_date (DateTimeField): Дата и время поиска (первичный ключ).
        search_type (CharField): Тип поиска (вид запроса).
        search_name_movie_or_series (Optional[str]): Название фильма или сериала для поиска.
        search_rating (Optional[str]): Рейтинг для поиска.
        search_low_budget_movie (Optional[str]): Низкобюджетный диапазон для поиска.
        search_high_budget_movie (Optional[str]): Высокобюджетный диапазон для поиска.
        search_genre (str): Жанр фильма или сериала.
        search_amount (int): Количество результатов, выводимых пользователю.
    """

    search_date = DateTimeField(primary_key=True)  # дата поиска
    search_type = CharField(max_length=100)  # вид запроса
    search_name_movie_or_series = CharField(
        max_length=50, null=True
    )  # название фильма/сериала для поиска
    search_rating = CharField(max_length=100, null=True)  # рейтинг для поиска
    search_low_budget_movie = CharField(
        max_length=100, null=True
    )  # бюджет низкобюджетных фильмов/сериалов для поиска
    search_high_budget_movie = CharField(
        max_length=100, null=True
    )  # бюджет высокобюджетных фильмов/сериалов для поиска
    search_genre = CharField(max_length=30)  # жанр для поиска
    search_amount = IntegerField()  # количество выводимых результатов


class FoundHistory(BaseModel):
    """
    Модель для хранения истории найденных фильмов и сериалов.

    Атрибуты:
        found_date (DateTimeField): Дата и время записи (первичный ключ).
        found_id (Optional[int]): Уникальный идентификатор фильма/сериала.
        found_name_movie_or_series (Optional[str]): Название найденного фильма/сериала.
        found_description_movie_or_series (Optional[str]): Описание найденного фильма/сериала.
        found_rating (Optional[str]): Рейтинг найденного фильма/сериала.
        found_year_of_production (Optional[int]): Год производства.
        found_genre (Optional[str]): Жанр.
        found_age_rating (Optional[int]): Возрастной рейтинг.
        found_poster (Optional[str]): Ссылка на постер.
        watched_movie (bool): Флаг, отмечающий был ли фильм/сериал просмотрен (по умолчанию False).
    """

    found_date = DateTimeField(primary_key=True)  # найденное по дате и времени
    found_id = IntegerField(null=True)  # найденный id
    found_name_movie_or_series = CharField(
        max_length=50, null=True
    )  # найденное название фильма/сериала
    found_description_movie_or_series = TextField(
        null=True
    )  # найденное описание фильма/сериала
    found_rating = CharField(max_length=10, null=True)  # найденный рейтинг
    found_year_of_production = IntegerField(null=True)  # найденный год производства
    found_genre = CharField(max_length=30, null=True)  # найденный жанр
    found_age_rating = IntegerField(null=True)  # найденный возрастной рейтинг
    found_poster = CharField(
        max_length=255, null=True
    )  # найденный постер (ссылка на постер)
    watched_movie = BooleanField(default=False)

import logging

from peewee import *

from database.models import FoundHistory, SearchHistory, db


def create_connect_models():
    """
    Устанавливает соединение с базой данных и создаёт таблицы,
    если они ещё не существуют: SearchHistory и FoundHistory.

    Обрабатывает ошибки соединения.

    После создания таблиц выводится информационное сообщение.
    """
    try:
        db.connect()
        logging.info("Подключение к базе данных успешно.")
        db.create_tables([SearchHistory, FoundHistory])
        logging.info('Определение таблиц "SearchHistory" и "FoundHistory" завершено.')
        print('Определение таблиц "SearchHistory" и "FoundHistory" завершено.')
    except OperationalError as exc:
        logging.error(f"Ошибка операционной базы данных: {exc}", exc_info=False)
        print(f"Ошибка операционной базы данных: {exc}")
    except IntegrityError as exc:
        logging.error(f"Ошибка целостности данных: {exc}", exc_info=False)
        print(f"Ошибка целостности данных: {exc}")
    except Exception as exc:
        logging.error(f"Непредвиденная ошибка: {exc}", exc_info=False)
        print(f"Непредвиденная ошибка: {exc}")


if __name__ == "__main__":
    create_connect_models()

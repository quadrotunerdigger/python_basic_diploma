import os
from dotenv import load_dotenv, find_dotenv

if not find_dotenv():
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv()

# Токен бота Telegram для авторизации и работы с Bot API
TOKEN = os.getenv("BOT_TOKEN")
# TOKEN = "8383766434:AAE5HRAnq9v0WNPZv5KptCJd7CwjTfepDXM"

# Ключ API для доступа к неофициальному API КиноПоиска (https://api.kinopoisk.dev)
KP_API_KEY = os.getenv("KP_API_KEY")
# KP_API_KEY = "1R57NPR-YKGM9TZ-PNRD8YF-37GZKVA"

# Базовый URL для запросов к API КиноПоиска
url_kp = "https://api.kinopoisk.dev"

# Заголовки HTTP-запросов к API, включающие ключ авторизации и формат данных
headers = {
    "accept": "application/json",  # Ожидаемый формат ответа — JSON
    "X-API-KEY": KP_API_KEY,  # Ключ API, необходимый для аутентификации запросов
}

# Путь к базе данных SQLite для хранения истории найденных фильмов
DB_PATH = os.path.join('/databse', 'found_history.db')

# Формат даты и времени для отображения и хранения
DATE_TIME_FORMAT = "%d.%m.%Y %H:%M:%S"





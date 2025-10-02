import os
from dotenv import load_dotenv, find_dotenv

current_dir = os.path.abspath(os.path.dirname(__file__))
env_path = os.path.join(current_dir, "..", "utils", ".env")
env_path = os.path.abspath(env_path)  # нормализуем путь

# Проверяем наличие файла .env
from dotenv import find_dotenv

if not os.path.exists(env_path):
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv(env_path)

# Токен бота Telegram для авторизации и работы с Bot API
TOKEN = os.getenv("BOT_TOKEN")

# Ключ API для доступа к неофициальному API КиноПоиска (https://api.kinopoisk.dev)
KP_API_KEY = os.getenv("KP_API_KEY")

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





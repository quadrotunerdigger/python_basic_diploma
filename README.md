# Асинхронный Telegram-бот для работы с API Кинопоиска

Проект, разработанный на языке Python, для взаимодействия с API Кинопоиска (https://kinopoisk.dev/)

## Telegram-бот включает в себя

- Асинхронное взаимодействие с Telegram API через aiogram
- Хранение состояний пользователей через FSM в памяти
- Модульная архитектура с разделением обработчиков по категориям
- Интеграция с базой данных через ORM для хранения истории и пользовательских данных
- Проверка и валидация пользовательских вводов (например, рейтинги, бюджеты)
- Расширенные команды для фильтрации и сортировки данных (по жанрам, датам и т.п.)
- Гибкое логирование работы бота в файл

## Telegram-бот выполняет функции (кратко)

- /echo — Обработчик, который получает сообщение и отправляет его обратно пользователю как есть.
- /movie_search — Принимает ввод названия фильма, жанра фильма/сериала, количества выводимых результатов и выводит результаты.
- /movie_by_rating — Принимает ввод (одиночное число или диапазон) рейтинга, жанра фильма/сериала, сортировки(по убыванию/по возрастанию), количества выводимых результатов и выводит результаты.
- /low_budget_movie — Принимает ввод (одиночное число или диапазон) бюджета низкобюджетных фильмов, жанра фильма/сериала, сортировки(по убыванию/по возрастанию), количества выводимых результатов и выводит результаты.
- /high_budget_movie — Принимает ввод (одиночное число или диапазон) бюджета высокобюджетных фильмов, жанра фильма/сериала, сортировки(по убыванию/по возрастанию), количества выводимых результатов и выводит результаты.
- /history — Позволяет пользователю выбрать дату из истории и увидеть результаты прошлых поисков.
- /stop — Обрывает текущий диалог, очищает состояния и сообщает пользователю, что бот остановлен.

## Начало работы

Для работы Вам нужно клонировать репозиторий в Ваш проект.

## Установка зависимостей

Введите в консоли: pip install -r requirements.txt

## Получение ключа от API Кинопоиска

Для работы с API Кинопоиска Вам необходимо получить токен в боте (https://t.me/kinopoiskdev_bot).  
После получения токена, Вам необходимо авторизоваться в Документации (https://api.kinopoisk.dev/documentation).

## Получение ключа Телеграм бота

Для запуска и работы бота необходимо получить токен у официального бота Telegram BotFather (@BotFather)  
Напишите команду /newbot и следуйте инструкциям для создания нового бота.

## Сохранение индивидуальных ключей

Cкопируйте Ваши ключи от Телеграм бота и API Кинопоиска в файл ".env"
Теперь Telegram-бот готов к использованию.

## Запуск Телеграм бота

Телеграм бот запускается из консоли по команде "python main.py" или по кнопке "Run" из IDE.

## Описание API функций по ТЗ Телеграм бота:

### 1. Функция '/movie_search' (поиск фильма/сериала по названию):

- Позволяет искать фильмы по названию и выбранному жанру с запросом количества выводимых результатов.  
- Создаёт обращение для поиска фильмов по названию и жанру по базовому адресу: https://api.kinopoisk.dev/v1.4/movie/search, с параметрами:        
page - страница (установлено "1"),    
limit - максимум 250 объектов (установлено "100"),    
query - название фильма/сериала.
Пример обращения: https://api.kinopoisk.dev/v1.4/movie/search?page=1&limit=100&query=%D0%91%D0%B0%D0%BB%D0%B5%D1%80%D0%B8%D0%BD%D0%B0.
- Получает ответ в виде словаря с ключом "docs", в котором содержатся списки с информацией по найденным фильмам/сериалам.    
Пример ответа: "docs": [{"id": 1047492, "name": "Балерина", "type": "movie", "year": 2025 ...}, ...]
- Перед выдачей информации в чат осуществляет фильтрацию результатов поиска: выбираются только те объекты, у которых жанр совпадает с искомым,
а также есть постер.
- Пример кода:
```python
@dp.message(StateFilter(MyStates.amount))
@log_async_handler
async def answer_amount_handler(message: Message, state: FSMContext) -> None:
    ...
    if data_type == "/movie_search":
        # Формируем URL для API-запроса к Kinopoisk для получения списка фильмов по названию.
        url = f"{url_kp}/v1.4/movie/search"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=100 - максимум 100 объектов,
        # query="data_name" - название фильма/сериала
        params = {"page": 1, "limit": 100, "query": data_name}
        try:
            # функция fetch_json асинхронно выполняет HTTP GET запрос и возвращает JSON ответ.
            found_info = await fetch_json(url, headers, params)
    ...
        matched_movies = []
        # Фильтрация результатов поиска: выбираются только те объекты, у которых жанр совпадает с искомым (data_genre),
        # а также есть постер с полным URL превью
        for item in found_info.get("docs", []):
            genres = [genre["name"].lower() for genre in item.get("genres", [])]
            if data_genre.lower() in genres:
                poster = item.get("poster")
                if poster is not None and poster.get("previewUrl") is not None:
                    if len(matched_movies) < data_amount:
                        matched_movies.append(item)
    ...
```

### 2. Функция '/movie_by_rating' (поиск фильмов/сериалов по рейтингу):

- Позволяет искать фильмы по рейтингу КП и выбранному жанру, напрвлением сортировки и запросом количества выводимых результатов.  
- Создаёт обращение для поиска фильмов по рейтингу КП и жанру по базовому адресу: https://api.kinopoisk.dev/v1.4/movie, с параметрами:        
page - страница (установлено "1"),    
limit - максимум 250 объектов (установлено "100"),   
sortField - сортировка по рейтингу Кинопоиска (установлено "rating.kp"),    
sortType - направление сортировки (установливается или "1" - по возрастанию или "-1" - по убыванию),
rating.kp - фильтр по рейтингу с учётом диапазона/значения (устанавливается например: 7, 10, 7.2-10, ...),    
genres.name - фильтр по жанру (устанавливается например: "боевик")      
Пример обращения: https://api.kinopoisk.dev/v1.4/movie?page=1&limit=100&sortField=rating.kp&sortType=-1&rating.kp=7-10&genres.name=%D0%B1%D0%BE%D0%B5%D0%B2%D0%B8%D0%BA.
- Получает ответ в виде словаря с ключом "docs", в котором содержатся списки с информацией по найденным фильмам/сериалам.    
Пример ответа: "docs": [{"id": 1047492, "name": "Балерина", "type": "movie", "year": 2025 ...}, ...]
- Перед выдачей информации в чат осуществляет фильтрацию результатов поиска: выбираются только те объекты, у только с непустым названием и с доступным превью постера.
- Пример кода:
```python
@dp.message(StateFilter(MyStates.amount))
@log_async_handler
async def answer_amount_handler(message: Message, state: FSMContext) -> None:
    ...
        elif data_type == "/movie_by_rating":
        # Формируем URL для API-запроса к Kinopoisk для получения списка фильмов с сортировкой по рейтингу
        url = f"{url_kp}/v1.4/movie"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=100 - максимум 100 объектов,
        # sortField="rating.kp" - сортировка по рейтингу Кинопоиска,
        # sortType=data_sort - направление сортировки (asc или desc),
        # rating.kp - фильтр по рейтингу с учётом диапазона/значения data_rating,
        # genres.name - фильтр по жанру
        params = {
            "page": 1,
            "limit": 100,
            "sortField": "rating.kp",
            "sortType": data_sort,
            "rating.kp": str(data_rating),
            "genres.name": str(data_genre),
        }

        try:
            # функция fetch_json асинхронно выполняет HTTP GET запрос и возвращает JSON ответ.
            found_info = await fetch_json(url, headers, params)
    ...
         # Фильтрация полученных фильмов: учитываем только с непустым названием и с доступным превью постера
        matched_movies = []
        for item in found_info.get("docs", []):
            if item.get("name") is not None:
                poster = item.get("poster")
                if poster is not None and poster.get("previewUrl") is not None:
                    if len(matched_movies) < data_amount:
                        matched_movies.append(item)
    ...
```

### 3. Функция '/low_budget_movie' (поиск фильмов/сериалов с низким бюджетом):

- Позволяет искать низкобюджетные фильмы/сериалы по выбранному жанру, напрвлением сортировки и запросом количества выводимых результатов.  
- Создаёт обращение для поиска фильмов по бюджету и жанру по базовому адресу: https://api.kinopoisk.dev/v1.4/movie, с параметрами:        
page - страница (установлено "1"),    
limit - максимум 250 объектов (установлено "250"),    
sortField - сортировка по бюджету Кинопоиска (установлено "budget.value"),        
sortType - направление сортировки (установливается или "1" - по возрастанию или "-1" - по убыванию),     
budget.value - фильтр бюджета (устанавливается например: 700000, 20000-12000000),    
genres.name - фильтр по жанру (устанавливается например: "боевик"),      
selectFields - ограничение возвращаемых полей для оптимизации обращения (установлено: "id", "type", "name", "description", "rating", "year", "genres", "ageRating", "poster", "budget")
Пример обращения: https://api.kinopoisk.dev/v1.4/movie?page=1&limit=250&sortField=budget.value&sortType=-1&budget.value=20000-12000000&genres.name=%D0%B1%D0%BE%D0%B5%D0%B2%D0%B8%D0%BA.
- Получает ответ в виде словаря с ключом "docs", в котором содержатся списки с информацией по найденным фильмам/сериалам.    
Пример ответа: "docs": [{"id": 1047492, "name": "Балерина", "type": "movie", "year": 2025 ...}, ...]
- Перед выдачей информации в чат осуществляет фильтрацию результатов поиска: выбираются только те объекты, которые соответствуют жанру, имеют название, постер превью, с бюджетом наиболее распространённой валюте в данном списке.
- Пример кода:
```python
@dp.message(StateFilter(MyStates.amount))
@log_async_handler
async def answer_amount_handler(message: Message, state: FSMContext) -> None:
    ...
        elif data_type == "/low_budget_movie":
        # Формируем URL для API-запроса к Kinopoisk для получения фильмов с сортировкой по значению бюджета
        url = f"{url_kp}/v1.4/movie"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=250 - максимум 250 объектов на странице,
        # sortField="budget.value" - сортировка по бюджету,
        # sortType=data_sort - направление сортировки (asc или desc),
        # budget.value - фильтр бюджета, который соответствует data_low_budget_movie (может быть диапазоном),
        # genres.name - фильтр по жанру,
        # selectFields - ограничение возвращаемых полей для оптимизации запроса
        params = {
            "page": 1,
            "limit": 250,
            "sortField": "budget.value",
            "sortType": data_sort,
            "budget.value": str(data_low_budget_movie),
            "genres.name": str(data_genre),
            "selectFields": (
                "id",
                "type",
                "name",
                "description",
                "rating",
                "year",
                "genres",
                "ageRating",
                "poster",
                "budget",
            ),
        }

        try:
            # функция fetch_json асинхронно выполняет HTTP GET запрос и возвращает JSON ответ.
            found_info = await fetch_json(url, headers, params)
    ...
        # Извлекаем список валют бюджетов из всех найденных фильмов для определения самой распространённой валюты
        currencies = [
            item.get("budget", {}).get("currency")
            for item in found_info.get("docs", [])
            if item.get("budget") and item.get("budget").get("currency")
        ]

        # Определяем наиболее часто встречаемую валюту среди найденных фильмов
        most_common_currency = Counter(currencies).most_common(1)
        if most_common_currency:
            most_common_currency = most_common_currency[0][0]
        else:
            most_common_currency = None

        matched_movies = []
        # Фильтрация результатов поиска: выбираем фильмы, которые соответствуют жанру, имеют название, постер с previewUrl,
        # и бюджет указан в наиболее распространённой валюте
        for item in found_info.get("docs", []):
            genres = [genre["name"].lower() for genre in item.get("genres", [])]
            if data_genre.lower() in genres:
                if item.get("name") is not None:
                    poster = item.get("poster")
                    budget = item.get("budget")
                    if poster is not None and poster.get("previewUrl") is not None:
                        if budget and budget.get("currency") == most_common_currency:
                            if len(matched_movies) < data_amount:
                                matched_movies.append(item)
    ...
```

### 4. Функция '/high_budget_movie' (поиск фильмов/сериалов с высоким бюджетом):

- Позволяет искать высокобюджетные фильмы/сериалы по выбранному жанру, напрвлением сортировки и запросом количества выводимых результатов.  
- Создаёт обращение для поиска фильмов по бюджету и жанру по базовому адресу: https://api.kinopoisk.dev/v1.4/movie, с параметрами:        
page - страница (установлено "1"),    
limit - максимум 250 объектов (установлено "250"),    
sortField - сортировка по бюджету Кинопоиска (установлено "budget.value"),        
sortType - направление сортировки (установливается или "1" - по возрастанию или "-1" - по убыванию),     
budget.value - фильтр бюджета (устанавливается например: 700000, 200000000, 12000000-1000000000),    
genres.name - фильтр по жанру (устанавливается например: "боевик"),      
selectFields - ограничение возвращаемых полей для оптимизации обращения (установлено: "id", "type", "name", "description", "rating", "year", "genres", "ageRating", "poster", "budget")
Пример обращения: https://api.kinopoisk.dev/v1.4/movie?page=1&limit=250&sortField=budget.value&sortType=-1&budget.value=12000000-1000000000&genres.name=%D0%B1%D0%BE%D0%B5%D0%B2%D0%B8%D0%BA.
- Получает ответ в виде словаря с ключом "docs", в котором содержатся списки с информацией по найденным фильмам/сериалам.    
Пример ответа: "docs": [{"id": 1047492, "name": "Балерина", "type": "movie", "year": 2025 ...}, ...]
- Перед выдачей информации в чат осуществляет фильтрацию результатов поиска: выбираются только те объекты, которые соответствуют жанру, имеют название, постер превью, с бюджетом наиболее распространённой валюте в данном списке.
- Пример кода:
```python
@dp.message(StateFilter(MyStates.amount))
@log_async_handler
async def answer_amount_handler(message: Message, state: FSMContext) -> None:
    ...
            elif data_type == "/high_budget_movie":
        # Формируем URL для API-запроса к Kinopoisk для получения фильмов с сортировкой по значению бюджет
        url = f"{url_kp}/v1.4/movie"
        # Задаём параметры запроса:
        # page=1 - первая страница,
        # limit=250 - максимум 250 объектов на странице,
        # sortField="budget.value" - сортировка по бюджету,
        # sortType=data_sort - направление сортировки (asc или desc),
        # budget.value - фильтр бюджета, равный data_high_budget_movie (может быть диапазоном),
        # genres.name - фильтр по жанру,
        # selectFields - ограничение возвращаемых полей для оптимизации запроса
        params = {
            "page": 1,
            "limit": 250,
            "sortField": "budget.value",
            "sortType": data_sort,
            "budget.value": str(data_high_budget_movie),
            "genres.name": str(data_genre),
            "selectFields": (
                "id",
                "type",
                "name",
                "description",
                "rating",
                "year",
                "genres",
                "ageRating",
                "poster",
                "budget",
            ),
        }

        try:
            # функция fetch_json асинхронно выполняет HTTP GET запрос и возвращает JSON ответ.
            found_info = await fetch_json(url, headers, params)
    ...
        # Извлекаем список валют бюджетов всех найденных фильмов для определения самой частой валюты
        currencies = [
            item.get("budget", {}).get("currency")
            for item in found_info.get("docs", [])
            if item.get("budget") and item.get("budget").get("currency")
        ]

        # Определяем наиболее часто встречаемую валюту бюджета
        most_common_currency = Counter(currencies).most_common(1)
        if most_common_currency:
            most_common_currency = most_common_currency[0][0]
        else:
            most_common_currency = None

        matched_movies = []
        # Фильтрация результатов: выбираем фильмы с указанным жанром, названием, постером и бюджетом в наиболее распространённой валюте
        for item in found_info.get("docs", []):
            genres = [genre["name"].lower() for genre in item.get("genres", [])]
            if data_genre.lower() in genres:
                if item.get("name") is not None:
                    poster = item.get("poster")
                    budget = item.get("budget")
                    if poster is not None and poster.get("previewUrl") is not None:
                        if budget and budget.get("currency") == most_common_currency:
                            if len(matched_movies) < data_amount:
                                matched_movies.append(item)
    ...
```

### 5. Функция '/history' (просмотр истории запросов и поиска фильма/сериала)

- Предоставляет пользователю выбор истории поиска по дате (список дат), если история поиска пуста - выводится сообщение "Нет данных за эту дату". Запросы направляются в таблицу FoundHistory на выборку записей по дате.     
- Сохраняет результат в локальный текстовый файл "logs.log", а пользователю отправляется первая часть истории (ограниченная длиной сообщения).
- - Пример кода:

```python

def register_date_handlers(current_dp: Dispatcher, history_command_handler: Callable):
    """
    Регистрирует командные обработчики для дат из истории найденных фильмов/сериалов.

    Извлекает уникальные даты из таблицы FoundHistory, формирует для каждой даты
    команду в формате "/YYYY_MM_DD", регистрирует для этих команд переданный обработчик.
    ...
    """

    current_dates: List[str] = []
    query = FoundHistory.select(FoundHistory.found_date)
    for record in query:
        str_date = record.found_date.strftime("%Y_%m_%d")
        if str_date not in current_dates:
            current_dates.append(str_date)

    uploaded_dates_commands = "".join([f"- /{date}\n" for date in current_dates])

    uploaded_dates_handler: List[str] = []
    lines = uploaded_dates_commands.split("\n")
    for line in lines:
        line = line.strip()
        if line.startswith("- /"):
            date = line[3:]
            if date:
                uploaded_dates_handler.append(date)

    for date_command in uploaded_dates_handler:
        current_dp.message.register(
            history_command_handler, Command(commands=[date_command])
        )


return uploaded_dates_commands, uploaded_dates_handler

...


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
        ...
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
        # Полный путь к папке utils (два уровня выше)
        utils_path = os.path.abspath(os.path.join(current_dir, '..', '..', 'database', 'history'))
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
```


## Остановка Телеграм бота

Телеграм бот останавливается из чата по команде "/stop" или по кнопке "Stop" из IDE.











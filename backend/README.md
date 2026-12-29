# Backend

Серверная часть проекта реализована на FastAPI и принимает расшифровку встречи, а затем формирует краткое резюме, список задач и ответственных с помощью LLM через OpenRouter.


## Запуск backend части проекта

### 1. Переход в директорию backend

Из корня проекта выполните:

```bash
cd backend
```

### 2. Создание виртуального окружения и установка зависимостей

Для backend требуется Python 3.12 или новее.

Создайте виртуальное окружение:

```bash
python -m venv venv
```

Активируйте окружение:

Для Windows:

```bash
venv\Scripts\activate
```

Для Linux или macOS:

```bash
source venv/bin/activate
```

Установите Poetry и зависимости проекта:

```bash
pip install poetry
poetry install
```

### 3. Настройка переменных окружения

Перед запуском создайте файл `.env` в директории `backend`. За основу можно взять `.env.example`:

```bash
cp .env.example .env
```

Укажите API-ключ OpenRouter:

```env
OPENROUTER_API_KEY=your_key
```

Также можно переопределить параметры модели и ограничения текста в `src/config/config.py`.

### 4. Запуск сервера

Запуск без автоматического перезапуска:

```bash
poetry run uvicorn src.main:app
```

Запуск в режиме разработки с автоматическим перезапуском:

```bash
poetry run uvicorn src.main:app --reload
```

По умолчанию сервер доступен по адресу:

```text
http://localhost:8000
```

Документация API доступна, например, через Swagger: `http://localhost:8000/docs`


## Структура backend проекта

- `src/main.py` — создание и подключение FastAPI-приложения
- `src/config` — настройки и переменные окружения
- `src/router` — API-маршруты
- `src/utils` — работа с LLM, промпты, обработка ошибок и схемы данных
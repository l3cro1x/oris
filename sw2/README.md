# ECHO₂

Соцсеть для публикации образов и идей: посты с фото, теги, комментарии, профили.

**Стек:** Python, Flask, PostgreSQL (psycopg 3), Jinja2, CSS.

## Запуск

Нужны Python 3.10+ и PostgreSQL (лучше 17+). Все команды выполняются из корня проекта.

1. Окружение и зависимости:

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

   На Linux и macOS активация: `source .venv/bin/activate`.

2. База данных (один раз, в пустую базу):

   ```bash
   createdb -U postgres echo
   psql -U postgres -d echo -f schema.sql
   ```

3. Переменные окружения (PowerShell):

   ```powershell
   $env:SECRET_KEY="длинная-случайная-строка"
   $env:DB_NAME="echo"
   $env:DB_USER="postgres"
   $env:DB_PASSWORD="ваш-пароль"
   ```

   `DB_HOST` и `DB_PORT` по умолчанию `localhost` и `5432`. На Linux и macOS вместо `$env:X="..."` пишите `export X="..."`.

4. Запуск:

   ```bash
   python app_run.py
   ```

   Сайт откроется на http://127.0.0.1:5000

## Структура

- `app/routes/`: обработчики страниц
- `app/repositories/`: запросы к базе
- `app/services/`: проверки и вспомогательные функции
- `app/templates/`, `app/static/`: шаблоны, стили, картинки
- `schema.sql`: схема базы

# BookNest 8B · FastAPI и PostgreSQL 17

## Запуск уже настроенного проекта

Из корня в Git Bash на Windows с Python 3.13:

```bash
cd backend
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

[Swagger UI](http://127.0.0.1:8000/docs) · [OpenAPI](../docs/lab8b/openapi.json) · [Postman](../docs/lab8b/booknest.postman_collection.json)

Settings читает DATABASE_URL из окружения или локального backend/.env. Окружение имеет приоритет. Скопируйте .env.example при первой установке, если .env отсутствует. Формат URL — postgresql+psycopg://booknest_api@localhost:5432/booknest_8b. Задайте пароль роли через локальный pgpass.conf либо добавьте перед @ двоеточие и URL-кодированный пароль в игнорируемом .env. Не публикуйте этот файл. Для обычного запуска не задавайте учётные данные администратора.

## Первичное развёртывание на свободной базе

На чистой машине сначала выполните в backend команду `python -m venv .venv`, затем активируйте окружение и установите зависимости по инструкции выше. В Git Bash:

```bash
export PATH="/c/Program Files/PostgreSQL/17/bin:$PATH"
psql -X -h localhost -U postgres -d postgres -W
```

В psql создайте роль только при её отсутствии. Пароль задаётся интерактивно. На текущей машине роль и обе базы уже существуют.

```sql
CREATE ROLE booknest_api LOGIN;
\password booknest_api
CREATE DATABASE booknest_8b TEMPLATE template0 ENCODING 'UTF8';
\q
```

Для отдельного теста используйте новое имя booknest_8b_test и в CREATE DATABASE, и в переменной target. Не загружайте seed.sql повторно. Временные переменные администратора ограничены подоболочкой Git Bash.

```bash
(
  set -e
  target=booknest_8b
  read -rsp 'postgres password: ' PGPASSWORD
  echo
  export PGPASSWORD PGCLIENTENCODING=UTF8
  export DATABASE_URL="postgresql+psycopg://postgres@localhost:5432/$target"
  alembic upgrade head
  alembic current
  alembic history
  alembic downgrade -1
  alembic upgrade head
  alembic check
  psql -X -v ON_ERROR_STOP=1 -h localhost -U postgres -d "$target" \
    -f ../db/seed.sql -f grants.sql -f ../db/check.sql
)
```

0001 создаёт семь таблиц, их ограничения и уникальный индекс основного жанра. 0002 добавляет индексы открытых выдач и истории. Откат с 0002 до 0001 удаляет только эти два индекса. Откат до base удаляет таблицы с данными. Для миграций нужен владелец объектов. grants.sql даёт приложению права на каталог и выдачу без DDL.

## Архитектура

Роутеры описывают HTTP и валидацию. Сервисы управляют транзакциями, бизнес-правилами, преобразованием в схемы №7 и ошибками. Репозитории выполняют select, изменения и блокировки. app/database.py создаёт engine и фабрику с expire_on_commit=False. Dependency get_db закрывает сессию после запроса. Сбой внутри Session.begin откатывает операцию.

Модели Author, Book, Genre, BookGenre, User, Profile, Loan находятся в app/models.py. Фильтр жанра использует EXISTS по всем жанрам. Ответ показывает только основной. PATCH жанра сохраняет прежнюю связь как дополнительную. Поле available управляет разрешением выдачи, при чтении дополнительно проверяется остаток. Удаление книги с историей возвращает 409.

POST /api/v1/loans принимает user_id, book_id, due_date, необязательные issued_at (сегодня), copies (1–3) и note. Срок строго позже даты выдачи. Дата выдачи не может быть в будущем. После проверки пользователя сервис блокирует книгу FOR UPDATE. Следующий SELECT при READ COMMITTED видит подтверждённые выдачи предыдущей транзакции. Если фонд за вычетом открытых выдач достаточен и выдача разрешена, INSERT и COMMIT дают 201. Иначе возвращается 409. Отсутствие записи даёт 404, ошибка входных данных 422. Все писатели должны соблюдать этот протокол.

## Проверки

```bash
curl -i http://127.0.0.1:8000/health
curl 'http://127.0.0.1:8000/api/v1/books?genre=classic&size=5&page=2'
curl -i -H 'Content-Type: application/json' -d '{"user_id":1,"book_id":6,"due_date":"2099-01-01"}' http://127.0.0.1:8000/api/v1/loans
```

На проверенной базе книга 6 уже выдана, ожидается 409. Для успешной выдачи используйте книгу 11 в основной базе один раз. Коллекция Postman тоже создаёт выдачу книги 11. Выполняйте её на свежем наборе.

Для автоматической проверки задайте DATABASE_URL роли приложения на **свежую** booknest_8b_test после seed и grants. Выполните `python verify_api.py`. Нужен свободный порт 18761. Скрипт запускает и останавливает Uvicorn, проверяет сохранение данных и оставляет одну новую выдачу. Повторный запуск требует свежего набора.

[Протокол HTTP](../docs/lab8b/full.txt) содержит сокращённые тела ответов. После перезапуска процессы 7700 и 1956 записали и прочитали одинаковые объекты. В конкурентном тесте дополнительная транзакция удерживала книгу 6, пока pg_stat_activity не показала два ожидающих запроса. После освобождения получены 201 и 409, в БД ровно одна активная выдача одного экземпляра.

[Первое развёртывание](../docs/lab8b/upgrade.txt) · [Оба отката и повторный upgrade](../docs/lab8b/rollback.txt). Сравнение с 8A в отдельной схеме подтвердило совпадение 32 колонок, 34 ограничений и 14 индексов. На второй базе alembic check также прошёл. Все 38 запросов коллекции проверены через HTTP по кодам ответа.

### N+1

Один вызов list_books с Pagination(1,5) на 30 книгах в новой сессии, без фильтра. Событие before_cursor_execute записывало только SQL без значений параметров. [До](../docs/lab8b/before.txt) в 0c4ff87 получено 66 запросов (книги, 30 загрузок связей, 5 жанров, 30 сумм). [После](../docs/lab8b/after.txt) в 04ebd03 получено 4 (COUNT, страница с остатком, две загрузки selectinload). Оба раза total=30, id от 1 до 5. Эффект включает перенос пагинации и подсчёта остатка в SQL. Для пустой страницы связанных запросов нет.

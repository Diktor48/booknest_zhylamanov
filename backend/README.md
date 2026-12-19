# BookNest 10 · FastAPI

Для ветки lab-10/integration используйте [актуальное руководство](../README.md). Адрес сервера задаётся в корневом .env, запуск из backend через `python run.py`. Регрессионная проверка выполняется командой `pytest -q`. Скрипты verify_api.py и verify_security.py относятся к старым веткам.

---

# BookNest 9 · аутентификация и выдачи

## Текущий запуск в Git Bash

Из корня в первом терминале:

```bash
cd backend
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python demo_users.py
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Запускайте demo_users.py только для задания или смены паролей. Скрытые приглашения запрашивают сначала пароль postgres, затем новые пароли member1@example.org (member) и member9@example.org (librarian). Если Git Bash не поддерживает скрытый ввод, откройте Windows PowerShell в backend и выполните `.\.venv\Scripts\python.exe .\demo_users.py`. Используйте разные пароли с буквами и цифрами длиной от 8 символов до 72 байт UTF-8. Скрипт меняет только эти две записи в выбранной базе и сохраняет bcrypt-хеши.

Во втором терминале из корня:

```bash
VITE_API_URL=http://127.0.0.1:8000 npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Откройте http://127.0.0.1:5173/loans. После входа вы вернётесь на запрошенную страницу. Зарегистрироваться можно на /register. Вкладка хранит access только в памяти. Перезагрузка, выход и 401 требуют повторного входа. Refresh доступен через API, клиент его не сохраняет. Страница /loans работает с PostgreSQL и показывает до 100 книг для выдачи. Старые формы /books/new и редактирования относятся к учебному mock из 6B. Не вводите там реальные персональные данные. Каталог Open Library остаётся отдельным.

## API

Swagger UI доступен по http://127.0.0.1:8000/docs. В Authorize вводите email в username. Регистрация POST /auth/register принимает JSON email и password. POST /auth/token использует form-urlencoded, POST /auth/refresh принимает JSON refresh_token. GET /auth/me возвращает id, email и role. Access действует 15 минут, refresh 7 дней. Смена пароля сама по себе не отзывает выданные токены.

GET и POST /api/v1/loans показывают выдачи и создают выдачу. GET /api/v1/loans/{loan_id} и POST /api/v1/loans/{loan_id}/return проверяют владельца. Для выдачи укажите book_id и due_date. Библиотекарь может дополнительно передать user_id. Правки каталога разрешены только библиотекарю.

[Аудит](../docs/security-review.md) · [OpenAPI №9](../docs/lab9/openapi.json) · [Postman №9](../docs/lab9/booknest.postman_collection.json). Коллекция выполняется последовательно в Runner. Задайте librarianPassword в приватной локальной переменной и не экспортируйте её. Нужна свободная книга 6. Остаются новый читатель и возвращённая выдача.

## Подготовка на чистой машине

На текущей машине обе базы и backend/.env уже настроены. На новой установите Python 3.13, PostgreSQL 17 и Node.js. Из корня выполните npm ci, затем в backend создайте окружение через python -m venv .venv и установите зависимости как выше. В psql под postgres выполните только для отсутствующих объектов:

```sql
CREATE ROLE booknest9_api LOGIN;
\password booknest9_api
CREATE DATABASE booknest_9 TEMPLATE template0 ENCODING 'UTF8';
CREATE DATABASE booknest_9_test TEMPLATE template0 ENCODING 'UTF8';
```

В backend создайте локальный .env по .env.example. Для нового файла следующая команда генерирует секрет без вывода на экран:

```bash
python -c "import pathlib,secrets; open('.env','x').write(pathlib.Path('.env.example').read_text().replace('SECRET_KEY=', 'SECRET_KEY='+secrets.token_urlsafe(48)))"
```

Добавьте URL-кодированный пароль роли перед @ через двоеточие в DATABASE_URL в локальном редакторе. SECRET_KEY обязателен. CORS_ORIGINS задаётся JSON-массивом явных адресов. Не добавляйте секреты в VITE_*.

Из backend с активным окружением выполните для двух пустых баз. Наполнение происходит на 0002, пока действует старый набор ролей:

```bash
(
  set -e
  export PATH="/c/Program Files/PostgreSQL/17/bin:$PATH"
  read -rsp 'postgres password: ' PGPASSWORD
  echo
  export PGPASSWORD PGCLIENTENCODING=UTF8
  for db in booknest_9 booknest_9_test; do
    export DATABASE_URL="postgresql+psycopg://postgres@localhost:5432/$db"
    alembic upgrade 0002
    psql -X -h localhost -U postgres -d "$db" -v ON_ERROR_STOP=1 -f ../db/seed.sql
    alembic upgrade head
    psql -X -h localhost -U postgres -d "$db" -v ON_ERROR_STOP=1 -f grants9.sql
    alembic check
  done
)
```

Запустите python demo_users.py для основной базы. Для тестовой выполните python demo_users.py --test и затем python verify_security.py. Откат 0003 удаляет хеши и флаги активности, переводит member в reader. Прежние admin автоматически не восстанавливаются. Не применяйте миграции к базам прошлых работ.

---

## Архив · BookNest 8B · FastAPI и PostgreSQL 17

Далее сохранена инструкция для ветки lab-8b/orm. Для №9 используйте команды выше.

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

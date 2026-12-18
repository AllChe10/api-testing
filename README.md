# API Testing на Python

[![Python tests](https://github.com/AllChe10/api-testing/actions/workflows/tests.yml/badge.svg)](https://github.com/AllChe10/api-testing/actions/workflows/tests.yml)

Учебный проект: клиент для JSONPlaceholder на Python и тесты к нему. Unit-тесты проверяют логику клиента с подменой HTTP-запросов через `unittest.mock`, интеграционные отправляют реальные запросы к API. В GitHub Actions запускаются unit-тесты с покрытием, Postman-коллекция и интеграционные тесты.

## Клиент

`api_client.py` содержит две функции:

- `get_user(user_id)` — `GET /users/{user_id}`, возвращает словарь с данными пользователя.
- `get_users()` — `GET /users`, возвращает список пользователей.

Запросы уходят с `timeout=10`. После ответа клиент вызывает `raise_for_status()`, поэтому HTTP-ошибки и тайм-ауты пробрасываются вызывающему коду.

## Что проверяют тесты

### Unit-тесты

`test_api.py` — 7 тестовых случаев. `requests.get` подменяется через `patch("api_client.requests.get")`:

- `get_user(1)` возвращает ожидаемый словарь, запрос уходит на `/users/1` с `timeout=10`, вызываются `raise_for_status()` и `.json()`;
- `get_user(1)` при статусах 400, 404 и 500 поднимает `requests.HTTPError`;
- `get_user(1)` и `get_users()` пробрасывают `requests.Timeout`;
- `get_users()` возвращает ожидаемый список, запрос уходит на `/users` с `timeout=10`, вызываются `raise_for_status()` и `.json()`.

### Интеграционные тесты

`test_api_integration.py` — 3 теста с реальными запросами к JSONPlaceholder:

- `get_user(1)` возвращает пользователя с набором обязательных ключей; `name` и `email` — непустые строки, `address` и `company` — словари;
- `get_user(11)` поднимает `requests.HTTPError` со статусом 404;
- `get_users()` возвращает непустой список: у каждого элемента есть обязательные ключи, `id` — целое число и не повторяется, `name` и `email` — строки, `address` и `company` — словари.

Длину списка тест не проверяет: пользователи могут добавиться, и проверка на конкретное число сломается на исправном API.

## Структура проекта

```text
api-testing/
├── .github/
│   └── workflows/
│       └── tests.yml
├── postman/
│   ├── collections/
│   │   └── jsonplaceholder/
│   └── environments/
│       └── jsonplaceholder.environment.yaml
├── api_client.py
├── test_api.py
├── test_api_integration.py
├── pytest.ini
├── requirements.txt
├── .gitignore
└── README.md
```

## Требования

- Python 3.12 или новее (в CI используется 3.12)
- Доступ в интернет для интеграционных тестов и Postman-коллекции

## Установка

Создай виртуальное окружение:

```bash
python -m venv .venv
```

Установи зависимости.

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

macOS / Linux:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

## Запуск тестов

Команды ниже даны для Windows PowerShell. В macOS и Linux путь к интерпретатору виртуального окружения — `.venv/bin/python`.

### Unit-тесты

Эти тесты не делают реальных HTTP-запросов.

```powershell
.\.venv\Scripts\python.exe -m pytest -v -m "not integration"
```

### Интеграционные тесты

Тесты ходят в реальный JSONPlaceholder, поэтому нужны сеть и доступность сервиса.

```powershell
.\.venv\Scripts\python.exe -m pytest -v -m integration
```

### Все тесты

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### Покрытие кода

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=api_client --cov-report=term-missing -m "not integration"
```

## GitHub Actions

Workflow `.github/workflows/tests.yml` запускается на `push` и `pull_request`. В нём три job:

- `test` — unit-тесты с покрытием (`--cov=api_client`);
- `postman` — запуск Postman-коллекции, отчёт загружается артефактом `postman-report`;
- `integration` — интеграционные тесты (`-m integration`).

Job `integration` отдельная, поэтому в списке проверок видно, какая часть упала. Job `integration` и `postman` обращаются к внешнему JSONPlaceholder: если сервис недоступен, они завершатся ошибкой.

## Postman-коллекция

Папка `postman/` — те же проверки JSONPlaceholder, но сохранёнными запросами, а не кодом. Postman в local mode хранит коллекцию файлами YAML, поэтому она лежит в репозитории и попадает в историю Git.

Коллекция `jsonplaceholder`:

| Запрос | Что проверяется |
|---|---|
| `Список пользователей` | GET `/users`: статус 200, 10 записей, у первого пользователя непустой email |
| `Пользователь не найден` | GET `/users/999`: статус 404, в теле нет поля email |
| `Создать пользователя` | POST `/users`: статус 201, в ответе числовой `id`, `name` совпадает с отправленным |

Адрес API вынесен в переменную `baseUrl` (`postman/environments/jsonplaceholder.environment.yaml`). Секретов в окружении нет.

Запуск (нужен Postman CLI):

```bash
postman collection run postman/collections/jsonplaceholder -e postman/environments/jsonplaceholder.environment.yaml
```

Без `-e` коллекция не получит `baseUrl` и запросы упадут.

JSONPlaceholder — учебный сервис: он принимает `POST /users` и отвечает 201, но созданный объект не сохраняет, а `GET /users/11` возвращает 404. Поэтому Postman-проверки смотрят на контракт ответа (статус, типы полей, эхо переданных данных), а не на сохранение записи.

## Стек

Python, `requests`, `pytest`, `pytest-cov`, `unittest.mock`, Postman CLI, GitHub Actions.

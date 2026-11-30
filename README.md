# API магазина ноутбуков (FastAPI + pytest)

Учебный проект: REST API с **LIST/DETAIL**, **позитивными и негативными тестами (по 15)**
и **обработкой ошибок** (404, 400, 405, 422, 500, 502, 504).
Отчёт о тестах генерирует библиотека **pytest-html**.

## Запуск на Windows
1. Установите Python 3.10+ (при установке поставьте галочку *Add Python to PATH*).
2. Распакуйте архив, дважды кликните **setup.bat** (один раз - ставит библиотеки).
3. **run_server.bat** - запуск API. Откройте http://127.0.0.1:8000/docs (Swagger) и сделайте скриншоты.
4. **run_tests.bat** - запуск 30 тестов, после них сам откроется `docs/report.html`.

### Ручной запуск (любая ОС)
```
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload  # сервер
python -m pytest               # тесты + docs/report.html
```

## Эндпоинты
| Метод | URL | Что делает |
|---|---|---|
| GET | /api/brands | **LIST** марок |
| GET | /api/brands/{id} | **DETAIL** марки (+ laptops_count) |
| GET | /api/brands/{id}/laptops | ноутбуки марки |
| GET | /api/laptops | **LIST** ноутбуков: `brand_id, min_price, max_price, search, sort, limit, offset` |
| GET | /api/laptops/{id} | **DETAIL** ноутбука |
| POST | /api/laptops | добавить ноутбук (201) |
| DELETE | /api/laptops/{id} | удалить (204) |
| GET | /api/laptops/{id}/supplier-price | цена у «внешнего поставщика» (может дать 502/504) |
| GET | /health | проверка сервера |

## Обработка ошибок
Все ошибки возвращаются в едином формате:
```json
{"error": {"status": 404, "title": "Not Found", "message": "Ноутбук с id=999 не найден", "path": "/api/laptops/999"}}
```
| Код | Когда |
|---|---|
| 400 | min_price > max_price |
| 404 | нет бренда/ноутбука, несуществующий маршрут |
| 405 | неверный HTTP-метод |
| 422 | неверные данные (id не число, limit=0, price<0, пустое тело) |
| 502 | внешний сервис (поставщик) вернул ошибку |
| 504 | внешний сервис не ответил вовремя |
| 500 | непредвиденная ошибка в коде (детали скрыты) |

## Тесты (30 штук)
- `tests/test_01_positive.py` - P01-P15, всё корректно, ждём 200/201/204
- `tests/test_02_negative.py` - N01-N15, ломаем запросы, ждём правильные ошибки
- 502/504 проверяются через `monkeypatch` (подмена внешнего сервиса), 500 - через `/api/debug/crash`
- В отчёте `docs/report.html` для каждого теста видны: описание, статус, время, а в раскрывающемся логе - запрос и ответ

## Структура
```
app/        main.py (эндпоинты), errors.py (обработчики ошибок), schemas.py, data.py, supplier.py
tests/      conftest.py, test_01_positive.py, test_02_negative.py
docs/       report.html (отчёт тестов), screenshots/ (скрины Swagger)
```

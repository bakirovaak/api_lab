"""Имитация внешнего сервиса поставщика.

В реальном проекте здесь был бы HTTP-запрос к чужому API. Он может упасть
(502) или не ответить (504) - это мы обрабатываем в app/errors.py,
а в тестах подменяем эту функцию через monkeypatch.
"""


def get_supplier_price(base_price: float) -> float:
    return round(base_price * 0.9, 2)

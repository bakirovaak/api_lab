"""НЕГАТИВНОЕ тестирование: 15 тестов. Ломаем запросы -> ждём правильные ошибки (404, 422, 400, 405, 502, 504, 500)."""
import pytest

from app import supplier
from app.errors import UpstreamError, UpstreamTimeout

VALID_LAPTOP = {"brand_id": 1, "model": "Test Book", "cpu": "Test CPU",
                "ram_gb": 16, "storage_gb": 512, "price": 999.0}


def assert_error_format(response, status):
    """Все ошибки API имеют единый формат {"error": {...}}."""
    assert response.status_code == status
    err = response.json()["error"]
    assert err["status"] == status
    assert err["title"] and err["message"] and err["path"]
    return err


def test_n01_brand_not_found(client):
    """N01. GET /api/brands/999 -> 404, сообщение про бренд"""
    err = assert_error_format(client.get("/api/brands/999"), 404)
    assert "Бренд" in err["message"]


def test_n02_laptop_not_found(client):
    """N02. GET /api/laptops/999 -> 404, сообщение про ноутбук"""
    err = assert_error_format(client.get("/api/laptops/999"), 404)
    assert "Ноутбук" in err["message"]


def test_n03_laptop_id_is_not_a_number(client):
    """N03. GET /api/laptops/abc -> 422, id должен быть числом"""
    assert_error_format(client.get("/api/laptops/abc"), 422)


def test_n04_limit_zero(client):
    """N04. GET /api/laptops?limit=0 -> 422 (limit >= 1)"""
    err = assert_error_format(client.get("/api/laptops", params={"limit": 0}), 422)
    assert err["details"][0]["field"] == "limit"


def test_n05_limit_too_big(client):
    """N05. GET /api/laptops?limit=1000 -> 422 (limit <= 100)"""
    assert_error_format(client.get("/api/laptops", params={"limit": 1000}), 422)


def test_n06_min_price_greater_than_max(client):
    """N06. ?min_price=2000&max_price=100 -> 400 Bad Request (логическая ошибка)"""
    err = assert_error_format(client.get("/api/laptops", params={"min_price": 2000, "max_price": 100}), 400)
    assert "min_price" in err["message"]


def test_n07_create_negative_price(client):
    """N07. POST с price=-5 -> 422, ошибка в поле price"""
    r = client.post("/api/laptops", json={**VALID_LAPTOP, "price": -5})
    err = assert_error_format(r, 422)
    assert any(d["field"] == "price" for d in err["details"])


def test_n08_create_missing_fields(client):
    """N08. POST с пустым телом {} -> 422, перечислены обязательные поля"""
    err = assert_error_format(client.post("/api/laptops", json={}), 422)
    fields = {d["field"] for d in err["details"]}
    assert {"brand_id", "model", "cpu", "ram_gb", "storage_gb", "price"} <= fields


def test_n09_create_unknown_brand(client):
    """N09. POST с brand_id=999 -> 404, такого бренда нет"""
    err = assert_error_format(client.post("/api/laptops", json={**VALID_LAPTOP, "brand_id": 999}), 404)
    assert "Бренд" in err["message"]


def test_n10_delete_not_found(client):
    """N10. DELETE /api/laptops/999 -> 404"""
    assert_error_format(client.delete("/api/laptops/999"), 404)


def test_n11_unknown_route(client):
    """N11. GET /api/phones (несуществующий маршрут) -> 404 в едином формате"""
    err = assert_error_format(client.get("/api/phones"), 404)
    assert err["path"] == "/api/phones"


def test_n12_method_not_allowed(client):
    """N12. PATCH /api/brands -> 405 Method Not Allowed"""
    assert_error_format(client.patch("/api/brands"), 405)


def test_n13_supplier_returns_502(client, monkeypatch):
    """N13. Поставщик вернул ошибку -> наш API отвечает 502 Bad Gateway"""
    def broken(_price):
        raise UpstreamError("поставщик недоступен")
    monkeypatch.setattr(supplier, "get_supplier_price", broken)
    err = assert_error_format(client.get("/api/laptops/1/supplier-price"), 502)
    assert "поставщика" in err["message"]


def test_n14_supplier_timeout_504(client, monkeypatch):
    """N14. Поставщик не ответил вовремя -> 504 Gateway Timeout"""
    def slow(_price):
        raise UpstreamTimeout()
    monkeypatch.setattr(supplier, "get_supplier_price", slow)
    assert_error_format(client.get("/api/laptops/1/supplier-price"), 504)


def test_n15_unhandled_exception_500(client):
    """N15. Непредвиденное исключение в коде -> 500, внутренности наружу не утекают"""
    r = client.get("/api/debug/crash")
    err = assert_error_format(r, 500)
    assert "boom" not in r.text  # текст исключения скрыт
    assert err["message"] == "Внутренняя ошибка сервера"

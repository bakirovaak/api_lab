"""ПОЗИТИВНОЕ тестирование: 15 тестов. Всё делаем правильно -> ждём успешные ответы."""


def test_p01_health(client):
    """P01. GET /health -> 200, сервер работает"""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_p02_list_brands(client):
    """P02. LIST: GET /api/brands -> 200, 5 марок"""
    r = client.get("/api/brands")
    assert r.status_code == 200
    brands = r.json()
    assert len(brands) == 5
    assert {"id", "name", "country", "founded"} <= set(brands[0])


def test_p03_brand_detail(client):
    """P03. DETAIL: GET /api/brands/1 -> 200, Apple и laptops_count=2"""
    r = client.get("/api/brands/1")
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "Apple"
    assert body["laptops_count"] == 2


def test_p04_brand_laptops(client):
    """P04. GET /api/brands/2/laptops -> 200, только ноутбуки Lenovo"""
    r = client.get("/api/brands/2/laptops")
    assert r.status_code == 200
    assert len(r.json()) == 2
    assert all(l["brand_id"] == 2 for l in r.json())


def test_p05_list_laptops(client):
    """P05. LIST: GET /api/laptops -> 200, есть total/limit/offset/items"""
    r = client.get("/api/laptops")
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 10
    assert body["limit"] == 10 and body["offset"] == 0
    assert len(body["items"]) == 10


def test_p06_filter_by_brand(client):
    """P06. Фильтр ?brand_id=3 -> только ASUS"""
    r = client.get("/api/laptops", params={"brand_id": 3})
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) == 2
    assert all(l["brand_id"] == 3 for l in items)


def test_p07_filter_by_price_range(client):
    """P07. Фильтр ?min_price=500&max_price=800 -> цены только в диапазоне"""
    r = client.get("/api/laptops", params={"min_price": 500, "max_price": 800})
    assert r.status_code == 200
    items = r.json()["items"]
    assert items, "ожидали хотя бы один ноутбук"
    assert all(500 <= l["price"] <= 800 for l in items)


def test_p08_search_by_model(client):
    """P08. Поиск ?search=macbook (без учёта регистра) -> 2 MacBook"""
    r = client.get("/api/laptops", params={"search": "macbook"})
    assert r.status_code == 200
    assert r.json()["total"] == 2


def test_p09_sort_price_desc(client):
    """P09. Сортировка ?sort=-price -> цены по убыванию"""
    r = client.get("/api/laptops", params={"sort": "-price"})
    prices = [l["price"] for l in r.json()["items"]]
    assert r.status_code == 200
    assert prices == sorted(prices, reverse=True)


def test_p10_pagination(client):
    """P10. Пагинация ?limit=3&offset=3 -> 3 элемента, total=10"""
    r = client.get("/api/laptops", params={"limit": 3, "offset": 3})
    body = r.json()
    assert r.status_code == 200
    assert len(body["items"]) == 3
    assert body["total"] == 10
    assert body["offset"] == 3


def test_p11_laptop_detail(client):
    """P11. DETAIL: GET /api/laptops/3 -> 200, ThinkPad X1 Carbon"""
    r = client.get("/api/laptops/3")
    assert r.status_code == 200
    body = r.json()
    assert body["model"] == "ThinkPad X1 Carbon"
    assert body["ram_gb"] == 16


def test_p12_create_laptop(client):
    """P12. POST /api/laptops с корректным телом -> 201, присвоен id=11"""
    payload = {"brand_id": 1, "model": "MacBook Air 15 M3", "cpu": "Apple M3",
               "ram_gb": 16, "storage_gb": 512, "price": 1299.0}
    r = client.post("/api/laptops", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 11
    assert body["model"] == "MacBook Air 15 M3"
    assert body["in_stock"] is True  # значение по умолчанию


def test_p13_created_laptop_is_available(client):
    """P13. После POST новый ноутбук доступен через DETAIL и виден в LIST"""
    payload = {"brand_id": 5, "model": "Nitro V 15", "cpu": "Intel Core i5-13420H",
               "ram_gb": 16, "storage_gb": 512, "price": 899.0}
    new_id = client.post("/api/laptops", json=payload).json()["id"]
    assert client.get(f"/api/laptops/{new_id}").status_code == 200
    assert client.get("/api/laptops").json()["total"] == 11


def test_p14_delete_laptop(client):
    """P14. DELETE /api/laptops/4 -> 204, затем DETAIL этого id -> 404"""
    r = client.delete("/api/laptops/4")
    assert r.status_code == 204
    assert client.get("/api/laptops/4").status_code == 404


def test_p15_supplier_price(client):
    """P15. GET /api/laptops/1/supplier-price -> 200, цена поставщика = 90% розницы"""
    r = client.get("/api/laptops/1/supplier-price")
    assert r.status_code == 200
    body = r.json()
    assert body["retail_price"] == 1099.0
    assert body["supplier_price"] == 989.1

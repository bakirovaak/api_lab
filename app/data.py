"""Данные магазина (в памяти). Для учебного проекта БД не нужна."""
import copy

_BRANDS = [
    {"id": 1, "name": "Apple", "country": "США", "founded": 1976},
    {"id": 2, "name": "Lenovo", "country": "Китай", "founded": 1984},
    {"id": 3, "name": "ASUS", "country": "Тайвань", "founded": 1989},
    {"id": 4, "name": "HP", "country": "США", "founded": 1939},
    {"id": 5, "name": "Acer", "country": "Тайвань", "founded": 1976},
]

_LAPTOPS = [
    {"id": 1, "brand_id": 1, "model": "MacBook Air 13 M2", "cpu": "Apple M2", "ram_gb": 8, "storage_gb": 256, "price": 1099.0, "in_stock": True},
    {"id": 2, "brand_id": 1, "model": "MacBook Pro 14 M3", "cpu": "Apple M3 Pro", "ram_gb": 18, "storage_gb": 512, "price": 1999.0, "in_stock": True},
    {"id": 3, "brand_id": 2, "model": "ThinkPad X1 Carbon", "cpu": "Intel Core i7-1355U", "ram_gb": 16, "storage_gb": 512, "price": 1649.0, "in_stock": True},
    {"id": 4, "brand_id": 2, "model": "IdeaPad Slim 3", "cpu": "AMD Ryzen 5 7520U", "ram_gb": 8, "storage_gb": 512, "price": 499.0, "in_stock": True},
    {"id": 5, "brand_id": 3, "model": "ROG Strix G16", "cpu": "Intel Core i9-13980HX", "ram_gb": 32, "storage_gb": 1024, "price": 1899.0, "in_stock": False},
    {"id": 6, "brand_id": 3, "model": "Zenbook 14 OLED", "cpu": "Intel Core Ultra 7", "ram_gb": 16, "storage_gb": 1024, "price": 1199.0, "in_stock": True},
    {"id": 7, "brand_id": 4, "model": "Pavilion 15", "cpu": "Intel Core i5-1335U", "ram_gb": 16, "storage_gb": 512, "price": 749.0, "in_stock": True},
    {"id": 8, "brand_id": 4, "model": "Omen 16", "cpu": "AMD Ryzen 7 7840HS", "ram_gb": 16, "storage_gb": 1024, "price": 1399.0, "in_stock": True},
    {"id": 9, "brand_id": 5, "model": "Aspire 5", "cpu": "Intel Core i5-1235U", "ram_gb": 8, "storage_gb": 512, "price": 579.0, "in_stock": True},
    {"id": 10, "brand_id": 5, "model": "Predator Helios 16", "cpu": "Intel Core i7-13700HX", "ram_gb": 16, "storage_gb": 1024, "price": 1599.0, "in_stock": False},
]

brands: list = []
laptops: list = []


def reset() -> None:
    """Вернуть данные к исходному состоянию (нужно тестам)."""
    brands[:] = copy.deepcopy(_BRANDS)
    laptops[:] = copy.deepcopy(_LAPTOPS)


reset()

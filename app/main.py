from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query, Response

from app import data, supplier
from app.errors import register_error_handlers
from app.schemas import Brand, Laptop, LaptopCreate

app = FastAPI(
    title="Магазин ноутбуков API",
    description="Учебный REST API: LIST / DETAIL, позитивные и негативные сценарии, обработка ошибок 404/422/502/504/500.",
    version="1.0.0",
)
register_error_handlers(app)


# ---------- служебное ----------
@app.get("/health", tags=["service"], summary="Проверка работы сервера")
def health():
    return {"status": "ok"}


@app.get("/api/debug/crash", tags=["service"], summary="Намеренно вызывает 500 (для теста)")
def crash():
    raise RuntimeError("boom")


# ---------- helpers ----------
def _find_brand(brand_id: int) -> dict:
    for b in data.brands:
        if b["id"] == brand_id:
            return b
    raise HTTPException(status_code=404, detail=f"Бренд с id={brand_id} не найден")


def _find_laptop(laptop_id: int) -> dict:
    for l in data.laptops:
        if l["id"] == laptop_id:
            return l
    raise HTTPException(status_code=404, detail=f"Ноутбук с id={laptop_id} не найден")


# ---------- БРЕНДЫ: LIST / DETAIL ----------
@app.get("/api/brands", response_model=list[Brand], tags=["brands"], summary="LIST: список марок")
def list_brands():
    return data.brands


@app.get("/api/brands/{brand_id}", tags=["brands"], summary="DETAIL: одна марка (+ число моделей)")
def brand_detail(brand_id: int):
    brand = _find_brand(brand_id)
    count = sum(1 for l in data.laptops if l["brand_id"] == brand_id)
    return {**brand, "laptops_count": count}


@app.get("/api/brands/{brand_id}/laptops", response_model=list[Laptop], tags=["brands"],
         summary="Ноутбуки конкретной марки")
def brand_laptops(brand_id: int):
    _find_brand(brand_id)
    return [l for l in data.laptops if l["brand_id"] == brand_id]


# ---------- НОУТБУКИ: LIST / DETAIL ----------
@app.get("/api/laptops", tags=["laptops"], summary="LIST: список ноутбуков (фильтры, поиск, сортировка, пагинация)")
def list_laptops(
    brand_id: Optional[int] = Query(None, ge=1, description="Фильтр по марке"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    search: Optional[str] = Query(None, min_length=1, description="Поиск по названию модели"),
    sort: Literal["price", "-price", "model"] = "model",
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=400, detail="min_price не может быть больше max_price")

    items = list(data.laptops)
    if brand_id is not None:
        items = [l for l in items if l["brand_id"] == brand_id]
    if min_price is not None:
        items = [l for l in items if l["price"] >= min_price]
    if max_price is not None:
        items = [l for l in items if l["price"] <= max_price]
    if search:
        items = [l for l in items if search.lower() in l["model"].lower()]

    key, rev = {"price": ("price", False), "-price": ("price", True), "model": ("model", False)}[sort]
    items.sort(key=lambda l: l[key], reverse=rev)

    total = len(items)
    return {"total": total, "limit": limit, "offset": offset, "items": items[offset: offset + limit]}


@app.get("/api/laptops/{laptop_id}", response_model=Laptop, tags=["laptops"], summary="DETAIL: один ноутбук")
def laptop_detail(laptop_id: int):
    return _find_laptop(laptop_id)


@app.post("/api/laptops", response_model=Laptop, status_code=201, tags=["laptops"], summary="Добавить ноутбук")
def create_laptop(payload: LaptopCreate):
    _find_brand(payload.brand_id)  # 404, если марки нет
    new_id = max((l["id"] for l in data.laptops), default=0) + 1
    laptop = {"id": new_id, **payload.model_dump()}
    data.laptops.append(laptop)
    return laptop


@app.delete("/api/laptops/{laptop_id}", status_code=204, tags=["laptops"], summary="Удалить ноутбук")
def delete_laptop(laptop_id: int):
    laptop = _find_laptop(laptop_id)
    data.laptops.remove(laptop)
    return Response(status_code=204)


# ---------- ВНЕШНИЙ СЕРВИС (502 / 504) ----------
@app.get("/api/laptops/{laptop_id}/supplier-price", tags=["supplier"],
         summary="Закупочная цена у поставщика (внешний сервис; может дать 502/504)")
def supplier_price(laptop_id: int):
    laptop = _find_laptop(laptop_id)
    price = supplier.get_supplier_price(laptop["price"])  # исключения обработаны в app/errors.py
    return {"laptop_id": laptop_id, "retail_price": laptop["price"], "supplier_price": price}

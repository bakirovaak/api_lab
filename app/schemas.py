from pydantic import BaseModel, Field


class Brand(BaseModel):
    id: int
    name: str
    country: str
    founded: int


class Laptop(BaseModel):
    id: int
    brand_id: int
    model: str
    cpu: str
    ram_gb: int
    storage_gb: int
    price: float
    in_stock: bool


class LaptopCreate(BaseModel):
    brand_id: int = Field(..., ge=1, examples=[1])
    model: str = Field(..., min_length=2, max_length=100, examples=["MacBook Air 15 M3"])
    cpu: str = Field(..., min_length=2, max_length=100, examples=["Apple M3"])
    ram_gb: int = Field(..., ge=4, le=128, examples=[16])
    storage_gb: int = Field(..., ge=64, le=8192, examples=[512])
    price: float = Field(..., gt=0, examples=[1299.0])
    in_stock: bool = True

from typing import Optional
from sqlmodel import SQLModel, Field

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sku: str = Field(index=True, unique=True)
    name: str
    category: str  # t-shirt, pants, jacket, shoes, etc.
    size: str  # S, M, L, XL, numeric, etc.
    color: str
    price: float
    stock: int = 0
    barcode: str | None = None  # EAN/UPC/QR text

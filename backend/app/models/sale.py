from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime

class Sale(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id")
    quantity: int
    total_price: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    supplier_id: int | None = Field(default=None, foreign_key="supplier.id")
    note: str | None = None

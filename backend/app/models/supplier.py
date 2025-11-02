from typing import Optional
from sqlmodel import SQLModel, Field

class Supplier(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    contact: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None

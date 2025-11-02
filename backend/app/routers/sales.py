from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db.database import engine
from ..models.sale import Sale
from ..models.product import Product
from ..core.deps import require_role
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/sales", tags=["sales"])

class SaleCreate(BaseModel):
    product_id: int
    quantity: int
    total_price: float
    supplier_id: int | None = None
    note: str | None = None

@router.get("/")
def list_sales(start: str | None = None, end: str | None = None):
    with Session(engine) as session:
        stmt = select(Sale)
        if start:
            stmt = stmt.where(Sale.created_at >= datetime.fromisoformat(start))
        if end:
            stmt = stmt.where(Sale.created_at <= datetime.fromisoformat(end))
        sales = session.exec(stmt.order_by(Sale.created_at.desc())).all()
        return sales

@router.post("/")
def create_sale(payload: SaleCreate, _: str = Depends(require_role("staff"))):
    with Session(engine) as session:
        product = session.get(Product, payload.product_id)
        if not product or product.stock < payload.quantity:
            raise HTTPException(400, "Insufficient stock or product not found")
        product.stock -= payload.quantity
        sale = Sale(product_id=payload.product_id, quantity=payload.quantity, total_price=payload.total_price, supplier_id=payload.supplier_id, note=payload.note)
        session.add(product); session.add(sale); session.commit(); session.refresh(sale)
        return sale

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db.database import engine
from ..models.product import Product
from ..core.deps import require_role
from pydantic import BaseModel

router = APIRouter(prefix="/products", tags=["products"])

class ProductCreate(BaseModel):
    sku: str
    name: str
    category: str
    size: str
    color: str
    price: float
    stock: int = 0
    barcode: str | None = None

class ProductUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    size: str | None = None
    color: str | None = None
    price: float | None = None
    stock: int | None = None
    barcode: str | None = None

@router.get("/")
def list_products(q: str | None = None, category: str | None = None, page: int = 1, page_size: int = 20):
    with Session(engine) as session:
        stmt = select(Product)
        if q:
            like = f"%{q}%"
            stmt = stmt.where((Product.name.ilike(like)) | (Product.sku.ilike(like)) | (Product.barcode.ilike(like)))
        if category:
            stmt = stmt.where(Product.category == category)
        total = session.exec(stmt).all()
        items = total[(page-1)*page_size: page*page_size]
        return {"items": items, "total": len(total)}

@router.post("/")
def create_product(payload: ProductCreate, _: str = Depends(require_role("staff"))):
    with Session(engine) as session:
        p = Product.model_validate(payload)
        session.add(p); session.commit(); session.refresh(p)
        return {"id": p.id}

@router.patch("/{pid}")
def update_product(pid: int, payload: ProductUpdate, _: str = Depends(require_role("staff"))):
    with Session(engine) as session:
        p = session.get(Product, pid)
        if not p: raise HTTPException(404, "Not found")
        data = payload.model_dump(exclude_unset=True)
        for k, v in data.items(): setattr(p, k, v)
        session.add(p); session.commit(); session.refresh(p)
        return p

@router.delete("/{pid}")
def delete_product(pid: int, _: str = Depends(require_role("admin"))):
    with Session(engine) as session:
        p = session.get(Product, pid)
        if not p: raise HTTPException(404, "Not found")
        session.delete(p); session.commit()
        return {"ok": True}

@router.post("/{pid}/restock")
def restock(pid: int, qty: int, _: str = Depends(require_role("staff"))):
    with Session(engine) as session:
        p = session.get(Product, pid)
        if not p: raise HTTPException(404, "Not found")
        p.stock += qty
        session.add(p); session.commit(); session.refresh(p)
        return p

@router.post("/{pid}/sell")
def sell(pid: int, qty: int, _: str = Depends(require_role("staff"))):
    with Session(engine) as session:
        p = session.get(Product, pid)
        if not p or p.stock < qty: raise HTTPException(400, "Insufficient stock or not found")
        p.stock -= qty
        session.add(p); session.commit(); session.refresh(p)
        return p

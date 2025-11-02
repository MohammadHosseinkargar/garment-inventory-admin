from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db.database import engine
from ..models.supplier import Supplier
from ..core.deps import require_role
from pydantic import BaseModel

router = APIRouter(prefix="/suppliers", tags=["suppliers"])

class SupplierCreate(BaseModel):
    name: str
    contact: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None

class SupplierUpdate(BaseModel):
    contact: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None

@router.get("/")
def list_suppliers():
    with Session(engine) as session:
        return session.exec(select(Supplier)).all()

@router.post("/")
def create_supplier(payload: SupplierCreate, _: str = Depends(require_role("staff"))):
    with Session(engine) as session:
        s = Supplier.model_validate(payload)
        session.add(s); session.commit(); session.refresh(s)
        return {"id": s.id}

@router.patch("/{sid}")
def update_supplier(sid: int, payload: SupplierUpdate, _: str = Depends(require_role("staff"))):
    with Session(engine) as session:
        s = session.get(Supplier, sid)
        if not s: raise HTTPException(404, "Not found")
        data = payload.model_dump(exclude_unset=True)
        for k, v in data.items(): setattr(s, k, v)
        session.add(s); session.commit(); session.refresh(s)
        return s

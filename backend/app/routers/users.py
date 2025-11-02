from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db.database import engine
from ..models.user import User
from ..core.deps import require_role
from ..core.security import get_password_hash
from pydantic import BaseModel

router = APIRouter(prefix="/users", tags=["users"])

class UserCreate(BaseModel):
    email: str
    full_name: str
    password: str
    role: str = "viewer"

class UserUpdate(BaseModel):
    full_name: str | None = None
    role: str | None = None
    password: str | None = None

@router.get("/")
def list_users(_: str = Depends(require_role("admin"))):
    with Session(engine) as session:
        return session.exec(select(User)).all()

@router.post("/")
def create_user(payload: UserCreate, _: str = Depends(require_role("admin"))):
    with Session(engine) as session:
        user = User(email=payload.email, full_name=payload.full_name, role=payload.role, hashed_password=get_password_hash(payload.password))
        session.add(user); session.commit(); session.refresh(user)
        return user

@router.patch("/{user_id}")
def update_user(user_id: int, payload: UserUpdate, _: str = Depends(require_role("admin"))):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user: raise HTTPException(404, "Not found")
        if payload.full_name is not None: user.full_name = payload.full_name
        if payload.role is not None: user.role = payload.role
        if payload.password is not None: user.hashed_password = get_password_hash(payload.password)
        session.add(user); session.commit(); session.refresh(user)
        return user

@router.delete("/{user_id}")
def delete_user(user_id: int, _: str = Depends(require_role("admin"))):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user: raise HTTPException(404, "Not found")
        session.delete(user); session.commit()
        return {"ok": True}

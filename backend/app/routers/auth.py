from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from ..db.database import engine
from ..models.user import User
from ..core.security import create_access_token, verify_password, get_password_hash
from ..core.config import settings
from pydantic import BaseModel
import jwt

router = APIRouter(prefix="/auth", tags=["auth"])

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class Login(BaseModel):
    email: str
    password: str

@router.post("/login", response_model=Token)
def login(payload: Login):
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == payload.email)).first()
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        token = jwt.encode({"sub": user.email, "role": user.role}, settings.JWT_SECRET, algorithm="HS256")
        return Token(access_token=token)

class Register(BaseModel):
    email: str
    full_name: str
    password: str
    role: str = "viewer"

@router.post("/register", response_model=Token)
def register(payload: Register):
    with Session(engine) as session:
        exists = session.exec(select(User).where(User.email == payload.email)).first()
        if exists:
            raise HTTPException(400, detail="Email already registered")
        user = User(email=payload.email, full_name=payload.full_name, hashed_password=get_password_hash(payload.password), role=payload.role)
        session.add(user); session.commit()
        token = jwt.encode({"sub": user.email, "role": user.role}, settings.JWT_SECRET, algorithm="HS256")
        return Token(access_token=token)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .db.database import init_db, engine
from sqlmodel import Session, select
from .models.user import User
from .core.security import get_password_hash
from .routers import auth, users, products, suppliers, sales, exports

app = FastAPI(title="Garment Inventory API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGINS] if settings.CORS_ORIGINS != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB and seed default admin
init_db()
with Session(engine) as session:
    exists = session.exec(select(User).where(User.email=="admin@example.com")).first()
    if not exists:
        admin = User(email="admin@example.com", full_name="Admin", role="admin", hashed_password=get_password_hash("admin"))
        session.add(admin); session.commit()

# Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(products.router)
app.include_router(suppliers.router)
app.include_router(sales.router)
app.include_router(exports.router)

@app.get('/health')
async def health():
    return {"ok": True}

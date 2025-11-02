from sqlmodel import SQLModel, create_engine
from ..core.config import settings

engine = create_engine(settings.DATABASE_URL, echo=False)

def init_db():
    from ..models import user, product, supplier, sale  # noqa
    SQLModel.metadata.create_all(engine)

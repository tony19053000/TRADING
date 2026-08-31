from sqlmodel import SQLModel, create_engine, Session
from app.config import settings

# Create SQLModel Engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)


def init_db():
    """Initialize database tables."""
    import app.models.database_models  # noqa: F401
    SQLModel.metadata.create_all(engine)



def get_session():
    """Dependency generator for database sessions."""
    with Session(engine) as session:
        yield session

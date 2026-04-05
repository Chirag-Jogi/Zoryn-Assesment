from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

# Use the explicitly defined SQLITE_URL from config.py
# For SQLite, the driver must be aiosqlite for async support
SQLALCHEMY_DATABASE_URL = settings.SQLITE_URL.replace("sqlite:///", "sqlite+aiosqlite:///")

# Create Async Engine
engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}, # Required for SQLite
    echo=False
)

# Create Async Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

Base = declarative_base()

async def get_db():
    """ Dependency for getting async database session """
    async with AsyncSessionLocal() as session:
        yield session

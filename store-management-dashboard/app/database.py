"""SQL database layer - SQLAlchemy async with Python SQL."""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import get_settings

settings = get_settings()
# Support both sync URL (postgresql://) and async (postgresql+asyncpg://)
db_url = settings.database_url
if db_url.startswith("sqlite"):
    engine = create_async_engine(db_url, connect_args={"check_same_thread": False})
else:
    if "+asyncpg" not in db_url and "postgresql" in db_url:
        db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    engine = create_async_engine(db_url, echo=settings.debug)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

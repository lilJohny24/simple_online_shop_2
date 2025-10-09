from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from settings import Settings

class Base(DeclarativeBase):
    pass

engine = create_async_engine(url=Settings().db_url, future=True, echo=True)

AsyncSessionFactory = async_sessionmaker(
    engine,
    autocommit=False,
    expire_on_commit=False,
)

async def get_db_session() -> AsyncSession:
    async with AsyncSessionFactory() as session:
        yield session

# НИКАКИХ ДРУГИХ ИМПОРТОВ!
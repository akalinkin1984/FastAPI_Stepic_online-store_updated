import os

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase


load_dotenv()

# Строка подключения для PostgreSQl
DATABASE_URL = (f"postgresql+asyncpg://{os.getenv('PG_USER')}:"
                f"{os.getenv('PG_PASSWORD')}@{os.getenv('PG_HOST')}:"
                f"{os.getenv('PG_PORT')}/{os.getenv('PG_NAME')}")

# Создаём Engine
async_engine = create_async_engine(DATABASE_URL, echo=True)

# Настраиваем фабрику сеансов
async_session_maker = async_sessionmaker(async_engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass

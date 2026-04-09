"""
MySQL client initialization using SQLAlchemy.
"""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from dotenv import load_dotenv

# Load environment variables from .env if it exists
load_dotenv()

# Updated MySQL Configuration
# We use the verified XAMPP string as the default fallback
# root:@ indicates user 'root' with NO password
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "mysql+aiomysql://root:@127.0.0.1:3306/adaptive_rag_db"
)

# Create the async engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Create a session maker for database operations
AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# Base class for our SQL models
Base = declarative_base()

# Dependency to get the DB session in FastAPI routes
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
"""
Database configuration and initialization
"""

import asyncio
import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import MetaData
import redis.asyncio as redis

from app.core.config import settings

# Database setup
Base = declarative_base()
metadata = MetaData()

# Async engine and session
engine = None
async_session = None
redis_client = None


async def init_database():
    """Initialize database connections"""
    global engine, async_session, redis_client
    
    try:
        # Initialize SQLAlchemy
        engine = create_async_engine(
            settings.DATABASE_URL,
            echo=settings.DEBUG,
            future=True
        )
        
        async_session = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
        
        # Initialize Redis
        redis_client = redis.from_url(settings.REDIS_URL)
        
        # Test connections
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        await redis_client.ping()
        
        logging.info("Database connections initialized successfully")
        
    except Exception as e:
        logging.error(f"Failed to initialize database: {e}")
        raise


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session"""
    if not async_session:
        raise RuntimeError("Database not initialized")
    
    async with async_session() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_redis() -> redis.Redis:
    """Get Redis client"""
    if not redis_client:
        raise RuntimeError("Redis not initialized")
    return redis_client


async def close_database():
    """Close database connections"""
    global engine, redis_client
    
    if engine:
        await engine.dispose()
    
    if redis_client:
        await redis_client.close()
    
    logging.info("Database connections closed")


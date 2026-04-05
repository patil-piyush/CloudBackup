from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

engine = create_async_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Create all tables if they don't exist."""
    async with engine.begin() as conn:
        await conn.execute(text("""
            CREATE EXTENSION IF NOT EXISTS "pgcrypto";
        """))

        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                storage_quota_bytes BIGINT DEFAULT 5368709120,
                storage_used_bytes BIGINT DEFAULT 0,
                plan_tier VARCHAR(20) DEFAULT 'free',
                created_at TIMESTAMP DEFAULT NOW()
            );
        """))

        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS backup_logs (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                backup_name VARCHAR(255) NOT NULL,
                version_number INTEGER DEFAULT 1,
                object_key VARCHAR(500) NOT NULL,
                file_count INTEGER,
                compressed_size_bytes BIGINT,
                encrypted_size_bytes BIGINT,
                checksum_sha256 VARCHAR(64),
                storage_class VARCHAR(50) DEFAULT 'STANDARD',
                status VARCHAR(20) DEFAULT 'success',
                created_at TIMESTAMP DEFAULT NOW()
            );
        """))

        await conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_backup_logs_user_id
            ON backup_logs(user_id);
        """))

        await conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_backup_logs_name
            ON backup_logs(user_id, backup_name);
        """))

    logger.info("Database tables ready.")

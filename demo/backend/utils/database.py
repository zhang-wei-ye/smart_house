"""
数据库连接工具

提供MySQL数据库连接管理，支持同步和异步操作。
使用SQLAlchemy 2.0作为ORM框架。
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager, asynccontextmanager
from typing import Generator, AsyncGenerator
import logging

from config import settings

logger = logging.getLogger(__name__)


# ============== 同步数据库配置 ==============

# 同步数据库引擎
# 使用连接池管理数据库连接，提高性能
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,           # 连接池大小
    max_overflow=20,        # 最大溢出连接数
    pool_pre_ping=True,     # 连接前检查连接是否有效
    pool_recycle=3600,      # 连接回收时间(秒)
    echo=settings.DEBUG     # 是否打印SQL语句
)

# 同步会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话（用于FastAPI依赖注入）
    
    Yields:
        Session: 数据库会话
        
    Example:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """
    数据库会话上下文管理器（用于非FastAPI场景）
    
    自动处理事务提交和回滚。
    
    Yields:
        Session: 数据库会话
        
    Example:
        with get_db_context() as db:
            db.add(new_item)
            # 自动提交
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database transaction error: {e}")
        raise
    finally:
        db.close()


# ============== 异步数据库配置 ==============

# 异步数据库URL (使用aiomysql驱动)
ASYNC_DATABASE_URL = settings.DATABASE_URL.replace(
    "mysql+pymysql://",
    "mysql+aiomysql://"
)

# 异步数据库引擎
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=settings.DEBUG
)

# 异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False
)


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取异步数据库会话（用于FastAPI异步依赖注入）
    
    Yields:
        AsyncSession: 异步数据库会话
        
    Example:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_async_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


@asynccontextmanager
async def get_async_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    异步数据库会话上下文管理器
    
    自动处理事务提交和回滚。
    
    Yields:
        AsyncSession: 异步数据库会话
        
    Example:
        async with get_async_db_context() as db:
            db.add(new_item)
            await db.commit()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Async database transaction error: {e}")
            raise
        finally:
            await session.close()


# ============== 数据库工具函数 ==============

def check_database_connection() -> bool:
    """
    检查数据库连接是否正常
    
    Returns:
        bool: 连接是否正常
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection successful")
        return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


async def check_async_database_connection() -> bool:
    """
    检查异步数据库连接是否正常
    
    Returns:
        bool: 连接是否正常
    """
    try:
        async with async_engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Async database connection successful")
        return True
    except Exception as e:
        logger.error(f"Async database connection failed: {e}")
        return False


def init_database():
    """
    初始化数据库（创建所有表）
    
    注意：生产环境应使用Alembic迁移
    """
    from models.database import Base
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")


def drop_database():
    """
    删除所有数据库表
    
    警告：此操作会删除所有数据，仅用于测试环境
    """
    from models.database import Base
    Base.metadata.drop_all(bind=engine)
    logger.warning("All database tables dropped")

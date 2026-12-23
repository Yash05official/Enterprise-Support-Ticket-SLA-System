
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings


# Ensure the database folder exists
Path("database").mkdir(exist_ok=True)


# Database connection URL from .env
DATABASE_URL = settings.DATABASE_URL


# Create SQLAlchemy engine
connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {
        "check_same_thread": False
    }

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args
)


# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class for all database models
Base = declarative_base()


# Database dependency for API routes
def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

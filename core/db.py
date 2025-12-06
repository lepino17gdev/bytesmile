"""
core/db.py
----------------
Database connection setup for ByteSmile.

This module defines:
- SQLAlchemy engine for PostgreSQL
- Session factory for database operations
- Global Base class for model declarations
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Environment-based DB configuration
DB_USER = os.getenv("POSTGRES_USER", "bytesmile")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "bytesmile123")
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "bytesmile_db")

# SQLAlchemy database URL
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Engine and Session setup
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Global Base class for all models
Base = declarative_base()

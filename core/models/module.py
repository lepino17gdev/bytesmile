"""
core/models/module.py
----------------------
Database model for module management in ByteSmile.

Defines:
- Module: Tracks installed or active modules in each clinic instance.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from core.db import Base


class Module(Base):
    """Represents a module installed in a ByteSmile instance."""
    __tablename__ = "core_modules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    version = Column(String(20))
    enabled = Column(Boolean, default=True)
    license_key = Column(String(255))
    is_core = Column(Boolean, default=False)
    permission_based = Column(Boolean, default=True)
    installed_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Module(name={self.name}, version={self.version}, enabled={self.enabled})>"

# core/models/role.py
from sqlalchemy import Column, Integer, String
from core.db import Base

class Role(Base):
    __tablename__ = "core_roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String, nullable=True)

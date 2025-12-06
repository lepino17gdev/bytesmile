"""
core/models/user.py
-------------------
Enhanced User model for ByteSmile system (staff accounts).
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Boolean,
    DateTime,
    Text,
    func,
)
from sqlalchemy.orm import relationship
from core.db import Base


class User(Base):
    __tablename__ = "core_users"

    # 🧩 Primary identity
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)

    # 👥 Role & position
    role_id = Column(Integer, ForeignKey("core_roles.id"), nullable=True)
    position_title = Column(String(100), nullable=True)  # e.g., Dentist, Assistant, Receptionist
    department = Column(String(100), nullable=True)  # optional grouping
    is_active = Column(Boolean, default=True)

    # ☎️ Contact & profile
    full_name = Column(String(150), nullable=True)
    phone = Column(String(50), nullable=True)
    address = Column(Text, nullable=True)
    avatar_url = Column(String(255), nullable=True)

    # 🕒 Audit / tracking
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    last_login_ip = Column(String(45), nullable=True)

    # 🔗 Relationships
    role = relationship("Role", backref="users", lazy="joined")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role.name if self.role else None}')>"

    # ✅ Convenience helpers
    def has_role(self, role_name: str) -> bool:
        return bool(self.role and self.role.name.lower() == role_name.lower())

    def is_superadmin(self) -> bool:
        return self.has_role("superadmin")

    def is_admin(self) -> bool:
        return self.has_role("admin")

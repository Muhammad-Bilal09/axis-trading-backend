from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.aps_database import Base
import enum
from models.aps_report import Report  # agar Report model aps_report.py mein hai


class UserRole(str, enum.Enum):
    """Fixed 5 roles as per client requirement"""
    MASTER_ADMIN = "MASTER_ADMIN"
    INSTITUTIONAL = "INSTITUTIONAL"
    BROKERAGE = "BROKERAGE"
    REALTOR = "REALTOR"
    CONSUMER = "CONSUMER"
    DEMO = "DEMO"  # Demo users ke liye


class User(Base):
    """
    User Model - Role-based authentication ke liye
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    
    # Role-based access
    role = Column(Enum(UserRole), nullable=False, default=UserRole.CONSUMER)
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Demo user specific
    is_demo = Column(Boolean, default=False)
    demo_expires_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.email} - {self.role}>"
    
    def is_demo_expired(self):
        """Check if demo user has expired"""
        if not self.is_demo:
            return False
        if self.demo_expires_at is None:
            return False
        from datetime import datetime, timezone
        return datetime.now(timezone.utc) > self.demo_expires_at
# Database model for APS Reports

from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from db.aps_database import Base

class Report(Base):
    __tablename__ = "reports"
    
    id = Column(String(36), primary_key=True, index=True)  # UUID
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # File information
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)  # Input CSV path
    scored_csv_path = Column(String(500), nullable=True)  # Output CSV path
    pdf_path = Column(String(500), nullable=True)  # Output PDF path
    
    # Processing status
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Statistics (optional - can be populated from health check)
    total_records = Column(Integer, nullable=True)
    median_equity = Column(String(20), nullable=True)
    median_ltv = Column(String(20), nullable=True)
    median_score = Column(String(20), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationship
    user = relationship("User", back_populates="reports")
    
    def __repr__(self):
        return f"<Report(id={self.id}, filename={self.original_filename}, status={self.status})>"
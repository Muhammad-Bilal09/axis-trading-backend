# Pydantic schemas for Report API

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ReportBase(BaseModel):
    original_filename: str

class ReportCreate(ReportBase):
    user_id: int

class ReportResponse(ReportBase):
    id: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    message: Optional[str] = None
    
    # Optional statistics
    total_records: Optional[int] = None
    median_equity: Optional[str] = None
    median_ltv: Optional[str] = None
    median_score: Optional[str] = None
    
    class Config:
        from_attributes = True

class ReportListResponse(BaseModel):
    reports: list[ReportResponse]
    total: int
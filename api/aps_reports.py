# API endpoints for APS Report Generation
# Integrates with existing FastAPI structure

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
from pathlib import Path
import uuid
from datetime import datetime

from core.aps_dependencies import get_db, get_current_user
from models.aps_report import Report
from schemas.aps_report import ReportCreate, ReportResponse
from engine.aps_pipeline import main as run_pipeline
from engine.aps_config import INPUT_DIR, OUTPUT_DIR

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])

@router.post("/upload", response_model=ReportResponse)
async def upload_csv_and_generate_report(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Upload a CSV file and generate APS Market Intelligence report
    
    Process:
    1. Validate file is CSV
    2. Save to input directory
    3. Process in background
    4. Return report ID for tracking
    """
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    # Generate unique filename
    report_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{report_id}_{timestamp}.csv"
    input_path = INPUT_DIR / safe_filename
    
    # Save uploaded file
    try:
        contents = await file.read()
        with open(input_path, 'wb') as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # Create report record
    report = Report(
        id=report_id,
        user_id=current_user.id,
        original_filename=file.filename,
        file_path=str(input_path),
        status="processing",
        created_at=datetime.utcnow()
    )
    
    db.add(report)
    db.commit()
    db.refresh(report)
    
    # Process in background
    background_tasks.add_task(process_report, report_id, str(input_path), db)
    
    return ReportResponse(
        id=report.id,
        original_filename=report.original_filename,
        status=report.status,
        created_at=report.created_at,
        message="Report processing started. Check status endpoint for updates."
    )

def process_report(report_id: str, csv_path: str, db: Session):
    """Background task to process CSV and generate report"""
    try:
        # Run APS pipeline
        exit_code = run_pipeline(csv_path)
        
        if exit_code == 0:
            # Update report status
            report = db.query(Report).filter(Report.id == report_id).first()
            if report:
                # Find generated files
                csv_filename = Path(csv_path).stem + "_APS_Scored.csv"
                pdf_filename = Path(csv_path).stem + "_APS_Report.pdf"
                
                report.status = "completed"
                report.scored_csv_path = str(OUTPUT_DIR / csv_filename)
                report.pdf_path = str(OUTPUT_DIR / pdf_filename)
                report.completed_at = datetime.utcnow()
                
                db.commit()
        else:
            # Processing failed
            report = db.query(Report).filter(Report.id == report_id).first()
            if report:
                report.status = "failed"
                report.error_message = "Processing pipeline failed"
                db.commit()
                
    except Exception as e:
        # Update report with error
        report = db.query(Report).filter(Report.id == report_id).first()
        if report:
            report.status = "failed"
            report.error_message = str(e)
            db.commit()

@router.get("/status/{report_id}", response_model=ReportResponse)
async def get_report_status(
    report_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get status of a report processing job"""
    
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return ReportResponse(
        id=report.id,
        original_filename=report.original_filename,
        status=report.status,
        created_at=report.created_at,
        completed_at=report.completed_at,
        error_message=report.error_message
    )

@router.get("/download/{report_id}/pdf")
async def download_pdf_report(
    report_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Download the generated PDF report"""
    
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    if report.status != "completed":
        raise HTTPException(status_code=400, detail=f"Report status: {report.status}")
    
    if not report.pdf_path or not Path(report.pdf_path).exists():
        raise HTTPException(status_code=404, detail="PDF file not found")
    
    return FileResponse(
        path=report.pdf_path,
        filename=f"APS_Report_{report_id}.pdf",
        media_type="application/pdf"
    )

@router.get("/download/{report_id}/csv")
async def download_scored_csv(
    report_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Download the scored CSV file"""
    
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    if report.status != "completed":
        raise HTTPException(status_code=400, detail=f"Report status: {report.status}")
    
    if not report.scored_csv_path or not Path(report.scored_csv_path).exists():
        raise HTTPException(status_code=404, detail="CSV file not found")
    
    return FileResponse(
        path=report.scored_csv_path,
        filename=f"APS_Scored_{report_id}.csv",
        media_type="text/csv"
    )

@router.get("/list", response_model=List[ReportResponse])
async def list_user_reports(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
    limit: int = 50
):
    """List all reports for current user"""
    
    reports = db.query(Report).filter(
        Report.user_id == current_user.id
    ).order_by(Report.created_at.desc()).limit(limit).all()
    
    return [
        ReportResponse(
            id=r.id,
            original_filename=r.original_filename,
            status=r.status,
            created_at=r.created_at,
            completed_at=r.completed_at,
            error_message=r.error_message
        )
        for r in reports
    ]

@router.delete("/{report_id}")
async def delete_report(
    report_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete a report and its associated files"""
    
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Delete files
    try:
        if report.file_path and Path(report.file_path).exists():
            Path(report.file_path).unlink()
        if report.scored_csv_path and Path(report.scored_csv_path).exists():
            Path(report.scored_csv_path).unlink()
        if report.pdf_path and Path(report.pdf_path).exists():
            Path(report.pdf_path).unlink()
    except Exception as e:
        # Log error but continue with DB deletion
        print(f"Error deleting files: {e}")
    
    # Delete DB record
    db.delete(report)
    db.commit()
    
    return {"message": "Report deleted successfully"}
"""
API routes for Plant Analysis Results (Output Table)

This module handles:
- Viewing AI analysis results and remedies
- Submitting new analysis results
- Querying analysis history
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.models.schemas import AnalysisResultCreate, AnalysisResultResponse
from app.models.database import PlantAnalysisResult, Plant
from config import get_db

router = APIRouter(prefix="/api/analysis-results", tags=["analysis-results"])


@router.get("/", response_model=List[AnalysisResultResponse])
async def get_all_analysis_results(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get all analysis results with pagination"""
    results = db.query(PlantAnalysisResult)\
        .order_by(PlantAnalysisResult.analysis_timestamp.desc())\
        .offset(offset)\
        .limit(limit)\
        .all()
    return results


@router.get("/{plant_id}", response_model=List[AnalysisResultResponse])
async def get_plant_analysis_results(
    plant_id: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all analysis results for a specific plant"""
    # Verify plant exists
    plant = db.query(Plant).filter(Plant.plant_id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    results = db.query(PlantAnalysisResult)\
        .filter(PlantAnalysisResult.plant_id == plant_id)\
        .order_by(PlantAnalysisResult.analysis_timestamp.desc())\
        .limit(limit)\
        .all()
    
    return results


@router.get("/{plant_id}/latest", response_model=Optional[AnalysisResultResponse])
async def get_latest_analysis_result(
    plant_id: str,
    db: Session = Depends(get_db)
):
    """Get the most recent analysis result for a plant"""
    # Verify plant exists
    plant = db.query(Plant).filter(Plant.plant_id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    result = db.query(PlantAnalysisResult)\
        .filter(PlantAnalysisResult.plant_id == plant_id)\
        .order_by(PlantAnalysisResult.analysis_timestamp.desc())\
        .first()
    
    if not result:
        return None
    
    return result


@router.post("/", response_model=AnalysisResultResponse)
async def create_analysis_result(
    analysis: AnalysisResultCreate,
    db: Session = Depends(get_db)
):
    """Create a new analysis result (usually from AI analysis)"""
    
    # Verify plant exists
    plant = db.query(Plant).filter(Plant.plant_id == analysis.plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Create analysis result
    db_analysis = PlantAnalysisResult(
        plant_id=analysis.plant_id,
        temperature=analysis.temperature,
        humidity=analysis.humidity,
        soil_moisture=analysis.soil_moisture,
        input_source=analysis.input_source,
        health_status=analysis.health_status,
        health_score=analysis.health_score,
        confidence_score=analysis.confidence_score,
        detected_disease=analysis.detected_disease,
        watering_recommendation=analysis.watering_recommendation,
        fertilization_recommendation=analysis.fertilization_recommendation,
        pest_control_recommendation=analysis.pest_control_recommendation,
        general_care_tips=analysis.general_care_tips,
        ai_provider=analysis.ai_provider,
        ai_model=analysis.ai_model,
        processing_time_ms=analysis.processing_time_ms,
    )
    
    db.add(db_analysis)
    db.commit()
    db.refresh(db_analysis)
    
    return db_analysis


@router.get("/healthstatus/summary")
async def get_health_status_summary(db: Session = Depends(get_db)):
    """Get summary of plant health statuses"""
    from sqlalchemy import func
    
    summary = db.query(
        PlantAnalysisResult.health_status,
        func.count(PlantAnalysisResult.id).label("count")
    ).group_by(PlantAnalysisResult.health_status).all()
    
    result = {
        "healthy": 0,
        "dehydrated": 0,
        "diseased": 0,
        "total": 0
    }
    
    for status, count in summary:
        if status:
            result[status.value] = count
            result["total"] += count
    
    return result


@router.get("/ai-provider/stats")
async def get_ai_provider_stats(db: Session = Depends(get_db)):
    """Get statistics on AI analysis by provider"""
    from sqlalchemy import func
    
    stats = db.query(
        PlantAnalysisResult.ai_provider,
        func.count(PlantAnalysisResult.id).label("count"),
        func.avg(PlantAnalysisResult.processing_time_ms).label("avg_time_ms")
    ).group_by(PlantAnalysisResult.ai_provider).all()
    
    result = {}
    for provider, count, avg_time in stats:
        if provider:
            result[provider] = {
                "count": count,
                "avg_processing_time_ms": round(avg_time, 2) if avg_time else 0
            }
    
    return result

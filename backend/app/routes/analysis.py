from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional
from app.models.schemas import (
    DiseaseAnalysisRequest,
    DiseaseAnalysisResponse,
    HealthStatus,
    SensorDataCreate,
)
from app.services.disease_detection import DiseaseDetectionService
from app.services.sensor_analysis import SensorAnalysisService
from datetime import datetime

router = APIRouter(prefix="/api/analyze", tags=["analysis"])

# Initialize services
disease_service = DiseaseDetectionService()
sensor_service = SensorAnalysisService()

@router.post("/image", response_model=DiseaseAnalysisResponse)
async def analyze_plant_image(request: DiseaseAnalysisRequest):
    """Analyze plant image for disease detection"""
    
    if not request.image_data:
        raise HTTPException(status_code=400, detail="Image data required")
    
    # Run disease detection
    disease_detected, disease_type, confidence, recommendations = \
        disease_service.analyze_image(request.image_data)
    
    # Determine health status
    if disease_detected:
        health_status = HealthStatus.DISEASED
    else:
        health_status = HealthStatus.HEALTHY
    
    return {
        "plant_id": request.plant_id,
        "disease_detected": disease_detected,
        "disease_type": disease_type,
        "confidence": confidence,
        "health_status": health_status,
        "recommendations": recommendations,
        "timestamp": datetime.now(),
    }

@router.post("/sensors")
async def analyze_sensors(sensor_data: SensorDataCreate):
    """Analyze sensor data for plant health"""
    
    # Convert to dictionary for analysis
    data_dict = sensor_data.dict()
    
    # Run sensor analysis
    health_score, analysis_details, status = \
        sensor_service.analyze_sensors(data_dict)
    
    # Get recommendations
    recommendations = sensor_service.get_sensor_recommendations(analysis_details)
    
    # Determine health status
    if status == "dehydrated":
        health_status = HealthStatus.DEHYDRATED
    elif status == "healthy":
        health_status = HealthStatus.HEALTHY
    else:
        # "stressed" or "critical" map to diseased for now
        health_status = HealthStatus.DISEASED
    
    return {
        "plant_id": sensor_data.plant_id,
        "health_score": health_score,
        "status": status,
        "health_status": health_status,
        "analysis_details": analysis_details,
        "recommendations": recommendations,
        "timestamp": datetime.now(),
    }

@router.post("/combined")
async def analyze_combined(
    plant_id: str,
    image_data: Optional[str] = None,
    sensor_data: Optional[SensorDataCreate] = None,
):
    """Analyze both image and sensor data together"""
    
    if not image_data and not sensor_data:
        raise HTTPException(
            status_code=400,
            detail="Either image_data or sensor_data required"
        )
    
    disease_detected = False
    disease_type = None
    disease_confidence = 0.0
    disease_recommendations = []
    
    sensor_health_score = 100.0
    sensor_analysis = {}
    sensor_recommendations = []
    
    # Analyze image if provided
    if image_data:
        disease_detected, disease_type, disease_confidence, disease_recommendations = \
            disease_service.analyze_image(image_data)
    
    # Analyze sensors if provided
    if sensor_data:
        data_dict = sensor_data.dict()
        sensor_health_score, sensor_analysis, _ = \
            sensor_service.analyze_sensors(data_dict)
        sensor_recommendations = sensor_service.get_sensor_recommendations(sensor_analysis)
    
    # Calculate combined health score
    if sensor_analysis:
        combined_score = disease_service.get_health_score(
            disease_detected,
            disease_confidence,
            sensor_health_score
        )
    else:
        combined_score = 100 - (disease_confidence * 100) if disease_detected else 100
    
    # Determine overall health status
    if disease_detected and sensor_data and \
       sensor_analysis.get("moisture", {}).get("status") == "critical_dehydration":
        health_status = HealthStatus.DISEASED
        severity = "CRITICAL"
    elif disease_detected:
        health_status = HealthStatus.DISEASED
        severity = "HIGH"
    elif sensor_data and sensor_analysis.get("moisture", {}).get("status") == "critical_dehydration":
        health_status = HealthStatus.DEHYDRATED
        severity = "HIGH"
    elif combined_score >= 80:
        health_status = HealthStatus.HEALTHY
        severity = "LOW"
    else:
        health_status = HealthStatus.DISEASED
        severity = "MEDIUM"
    
    # Combine recommendations
    all_recommendations = disease_recommendations + sensor_recommendations
    
    return {
        "plant_id": plant_id,
        "combined_health_score": combined_score,
        "health_status": health_status,
        "severity": severity,
        "disease_detected": disease_detected,
        "disease_type": disease_type,
        "disease_confidence": disease_confidence,
        "sensor_health_score": sensor_health_score,
        "sensor_analysis": sensor_analysis,
        "recommendations": all_recommendations,
        "timestamp": datetime.now(),
    }

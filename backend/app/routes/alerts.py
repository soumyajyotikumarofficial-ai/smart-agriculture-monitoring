from fastapi import APIRouter, HTTPException
from typing import List, Optional
from app.models.schemas import AlertResponse, SensorDataCreate
from app.services.alert_service import AlertService
from datetime import datetime

router = APIRouter(prefix="/api/alerts", tags=["alerts"])

# Initialize alert service
alert_service = AlertService()

# In-memory storage for alerts
alerts_db = {}
alert_counter = 0

@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    plant_id: Optional[int] = None,
    severity: Optional[str] = None,
    resolved: Optional[bool] = None,
):
    """Get all alerts with optional filtering"""
    alerts = list(alerts_db.values())
    
    if plant_id:
        alerts = [a for a in alerts if a["plant_id"] == plant_id]
    
    if severity:
        alerts = [a for a in alerts if a["severity"] == severity]
    
    if resolved is not None:
        alerts = [a for a in alerts if a.get("is_resolved", False) == resolved]
    
    return alerts

@router.post("/{plant_id}/generate")
async def generate_alerts(
    plant_id: int,
    sensor_data: SensorDataCreate,
    disease_detected: Optional[bool] = False,
    disease_type: Optional[str] = None,
    disease_confidence: Optional[float] = 0.0,
):
    """Generate alerts for a plant based on analysis"""
    global alert_counter
    
    from app.services.sensor_analysis import SensorAnalysisService
    sensor_service = SensorAnalysisService()
    
    # Analyze sensors
    data_dict = sensor_data.dict()
    _, sensor_analysis, _ = sensor_service.analyze_sensors(data_dict)
    
    # Generate alerts
    generated_alerts = alert_service.generate_alerts(
        plant_id,
        sensor_analysis,
        disease_detected,
        disease_type,
        disease_confidence,
    )
    
    # Store alerts in database
    for alert_data in generated_alerts:
        alert_counter += 1
        alert = {
            "id": alert_counter,
            **alert_data,
            "is_resolved": False,
            "created_at": datetime.now(),
            "resolved_at": None,
        }
        alerts_db[alert_counter] = alert
    
    return {
        "alerts_generated": len(generated_alerts),
        "alerts": [v for k, v in alerts_db.items() 
                  if v["plant_id"] == plant_id and not v["is_resolved"]],
    }

@router.get("/{alert_id}")
async def get_alert(alert_id: int):
    """Get specific alert details"""
    if alert_id not in alerts_db:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alerts_db[alert_id]

@router.patch("/{alert_id}/resolve")
async def resolve_alert(alert_id: int):
    """Mark alert as resolved"""
    if alert_id not in alerts_db:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert = alerts_db[alert_id]
    alert["is_resolved"] = True
    alert["resolved_at"] = datetime.now()
    
    return alert

@router.delete("/{alert_id}")
async def delete_alert(alert_id: int):
    """Delete an alert"""
    if alert_id not in alerts_db:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    del alerts_db[alert_id]
    return {"message": "Alert deleted successfully"}

@router.get("/summary/stats")
async def get_alert_statistics():
    """Get alert statistics"""
    total_alerts = len(alerts_db)
    unresolved = sum(1 for a in alerts_db.values() if not a.get("is_resolved", False))
    critical = sum(1 for a in alerts_db.values() 
                  if a.get("severity") == "critical" and not a.get("is_resolved"))
    high = sum(1 for a in alerts_db.values() 
              if a.get("severity") == "high" and not a.get("is_resolved"))
    
    return {
        "total_alerts": total_alerts,
        "unresolved_alerts": unresolved,
        "critical_alerts": critical,
        "high_alerts": high,
        "alert_types": {
            "disease": sum(1 for a in alerts_db.values() if a.get("type") == "disease"),
            "sensor": sum(1 for a in alerts_db.values() if a.get("type") == "sensor"),
            "combined": sum(1 for a in alerts_db.values() if a.get("type") == "combined"),
        }
    }

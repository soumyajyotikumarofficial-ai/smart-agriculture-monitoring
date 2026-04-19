from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.schemas import AlertResponse, AlertCreate, SensorDataCreate
from app.models.database import Alert
from config import get_db

router = APIRouter(prefix="/api/alerts", tags=["alerts"])

@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    plant_id: Optional[str] = None,
    severity: Optional[str] = None,
    resolved: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get all alerts with optional filtering"""
    query = db.query(Alert)
    
    if plant_id:
        query = query.filter(Alert.plant_id == plant_id)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    if resolved is not None:
        query = query.filter(Alert.is_resolved == (1 if resolved else 0))
    
    return query.order_by(Alert.created_at.desc()).all()

@router.post("/", response_model=AlertResponse)
async def create_alert(alert: AlertCreate, db: Session = Depends(get_db)):
    """Create a new alert"""
    db_alert = Alert(
        plant_id=alert.plant_id,
        title=alert.title,
        description=alert.description,
        severity=alert.severity,
        alert_type=alert.alert_type
    )
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert

@router.put("/{alert_id}/resolve")
async def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """Mark an alert as resolved"""
    from datetime import datetime
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_resolved = 1
    alert.resolved_at = datetime.now()
    db.commit()
    db.refresh(alert)
    return {"message": "Alert resolved", "alert": alert}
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

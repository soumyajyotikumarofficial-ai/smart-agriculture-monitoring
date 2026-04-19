from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.models.schemas import SensorDataCreate, SensorDataResponse, SensorDataBatchCreate
from app.models.database import SensorData, Plant
from config import get_db
import random

router = APIRouter(prefix="/api/sensor-data", tags=["sensor-data"])

@router.post("/", response_model=SensorDataResponse)
async def create_sensor_data(data: SensorDataCreate, db: Session = Depends(get_db)):
    """Create single sensor data record"""
    # Validate plant exists
    plant = db.query(Plant).filter(Plant.plant_id == data.plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    db_data = SensorData(
        plant_id=data.plant_id,
        temperature=data.temperature,
        humidity=data.humidity,
        soil_moisture=data.soil_moisture,
        input_source=data.input_source,
        disease_info=data.disease_info
    )
    db.add(db_data)
    db.commit()
    db.refresh(db_data)
    return db_data

@router.post("/batch")
async def create_sensor_data_batch(batch: SensorDataBatchCreate, db: Session = Depends(get_db)):
    """Create multiple sensor data records"""
    created_records = []
    
    for data in batch.data:
        # Validate plant exists
        plant = db.query(Plant).filter(Plant.plant_id == data.plant_id).first()
        if not plant:
            raise HTTPException(status_code=404, detail=f"Plant {data.plant_id} not found")
        
        db_data = SensorData(
            plant_id=data.plant_id,
            temperature=data.temperature,
            humidity=data.humidity,
            soil_moisture=data.soil_moisture,
            input_source=data.input_source,
            disease_info=data.disease_info
        )
        db.add(db_data)
        created_records.append(db_data)
    
    db.commit()
    for record in created_records:
        db.refresh(record)
    
    return {"message": f"Created {len(created_records)} sensor data records", "records": created_records}

@router.get("/", response_model=List[SensorDataResponse])
async def get_sensor_data(plant_id: str = None, limit: int = 100, db: Session = Depends(get_db)):
    """Get sensor data, optionally filtered by plant_id"""
    query = db.query(SensorData)
    if plant_id:
        query = query.filter(SensorData.plant_id == plant_id)
    return query.order_by(SensorData.created_on.desc()).limit(limit).all()

@router.get("/{record_id}/analysis")
async def get_sensor_data_analysis(record_id: int, db: Session = Depends(get_db)):
    """Get analysis and remedies for a specific sensor data record"""
    record = db.query(SensorData).filter(SensorData.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Sensor data record not found")
    
    from app.services.plant_analysis_service import PlantAnalysisService
    remedies = PlantAnalysisService.generate_remedies_based_on_analysis(record)
    
    return {
        "sensor_data": record,
        "analysis": {
            "health_status": "HEALTHY" if not record.disease_info else "DISEASED",
            "confidence_score": 0.85 if record.disease_info else 0.95,
            "detected_disease": record.disease_info,
            "remedies": remedies
        }
    }

@router.post("/simulate-rpi/{plant_id}")
async def simulate_rpi_data(plant_id: str, db: Session = Depends(get_db)):
    """Simulate Raspberry Pi sensor data input for a plant"""
    # Validate plant exists
    plant = db.query(Plant).filter(Plant.plant_id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Generate simulated sensor data
    temperature = round(random.uniform(15, 35), 2)  # 15-35°C
    humidity = round(random.uniform(30, 90), 2)     # 30-90%
    soil_moisture = round(random.uniform(20, 100), 2)  # 20-100%
    
    # Optional disease info (simulate occasional detection)
    disease_info = None
    if random.random() < 0.1:  # 10% chance
        diseases = ["Leaf spot", "Powdery mildew", "Root rot", "Aphid infestation"]
        disease_info = random.choice(diseases)
    
    db_data = SensorData(
        plant_id=plant_id,
        temperature=temperature,
        humidity=humidity,
        soil_moisture=soil_moisture,
        input_source="RPI",
        disease_info=disease_info
    )
    db.add(db_data)
    db.commit()
    db.refresh(db_data)
    
    # Generate and store analysis/remedies
    from app.services.plant_analysis_service import PlantAnalysisService
    remedies = PlantAnalysisService.generate_remedies_based_on_analysis(db_data)
    
    # Store analysis result
    analysis_result = PlantAnalysisService.store_analysis_result(
        db=db,
        plant_id=plant_id,
        sensor_data_id=db_data.id,
        health_status="HEALTHY" if not disease_info else "DISEASED",
        confidence_score=0.85 if disease_info else 0.95,
        detected_disease=disease_info,
        watering_recommendation=remedies["watering"],
        fertilization_recommendation=remedies["fertilization"],
        pest_control_recommendation=remedies["pest_control"],
        general_care_tips="; ".join(remedies["general_care"])
    )
    
    return {
        "message": "Simulated RPI data created with analysis",
        "data": db_data,
        "analysis": {
            "health_status": "HEALTHY" if not disease_info else "DISEASED",
            "remedies": remedies
        }
    }
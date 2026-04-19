from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.models.schemas import PlantCreate, PlantResponse
from app.models.database import Plant
from config import get_db

router = APIRouter(prefix="/api/plants", tags=["plants"])

@router.get("/", response_model=List[PlantResponse])
async def get_plants(db: Session = Depends(get_db)):
    """Get all monitored plants"""
    plants = db.query(Plant).all()
    return plants

@router.post("/", response_model=PlantResponse)
async def create_plant(plant: PlantCreate, db: Session = Depends(get_db)):
    """Register a new plant for monitoring"""
    # Check if plant_id already exists
    existing = db.query(Plant).filter(Plant.plant_id == plant.plant_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Plant with this ID already exists")
    
    db_plant = Plant(plant_id=plant.plant_id, plant_name=plant.plant_name)
    db.add(db_plant)
    db.commit()
    db.refresh(db_plant)
    return db_plant

@router.get("/{plant_id}", response_model=PlantResponse)
async def get_plant(plant_id: str, db: Session = Depends(get_db)):
    """Get specific plant details"""
    plant = db.query(Plant).filter(Plant.plant_id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    return plant

@router.put("/{plant_id}", response_model=PlantResponse)
async def update_plant(plant_id: str, plant: PlantCreate, db: Session = Depends(get_db)):
    """Update plant information"""
    db_plant = db.query(Plant).filter(Plant.plant_id == plant_id).first()
    if not db_plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Check if new plant_id conflicts
    if plant.plant_id != plant_id:
        existing = db.query(Plant).filter(Plant.plant_id == plant.plant_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Plant with this ID already exists")
    
    db_plant.plant_id = plant.plant_id
    db_plant.plant_name = plant.plant_name
    db.commit()
    db.refresh(db_plant)
    return db_plant

@router.delete("/{plant_id}")
async def delete_plant(plant_id: str, db: Session = Depends(get_db)):
    """Delete a plant"""
    db_plant = db.query(Plant).filter(Plant.plant_id == plant_id).first()
    if not db_plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    db.delete(db_plant)
    db.commit()
    return {"message": "Plant deleted successfully"}

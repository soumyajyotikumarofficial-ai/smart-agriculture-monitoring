from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime

class HealthStatus(str, Enum):
    """Plant health status enumeration"""
    HEALTHY = "healthy"
    DEHYDRATED = "dehydrated"
    DISEASED = "diseased"

class SeverityLevel(str, Enum):
    """Alert severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Plant Schemas
class PlantCreate(BaseModel):
    """Schema for creating a new plant"""
    name: str = Field(..., min_length=1, max_length=100)
    species: str = Field(..., min_length=1, max_length=100)
    variety: Optional[str] = None
    location: str = Field(..., min_length=1, max_length=100)
    soil_type: Optional[str] = None
    planting_date: Optional[datetime] = None

class PlantResponse(PlantCreate):
    """Schema for plant response"""
    id: int
    current_health_status: HealthStatus = HealthStatus.HEALTHY
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Sensor Data Schemas
class SensorDataCreate(BaseModel):
    """Schema for sensor data"""
    plant_id: int
    moisture: float = Field(..., ge=0, le=100)
    temperature: float = Field(..., ge=-50, le=60)
    humidity: float = Field(..., ge=0, le=100)
    ph: float = Field(..., ge=0, le=14)
    light_intensity: float = Field(..., ge=0)
    nitrogen: Optional[float] = None
    phosphorus: Optional[float] = None
    potassium: Optional[float] = None

class SensorDataResponse(SensorDataCreate):
    """Schema for sensor data response"""
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True

# Disease Analysis Schemas
class DiseaseAnalysisRequest(BaseModel):
    """Schema for disease analysis request"""
    plant_id: int
    image_data: Optional[str] = None  # Base64 encoded image
    sensor_data: Optional[SensorDataCreate] = None

class DiseaseAnalysisResponse(BaseModel):
    """Schema for disease analysis response"""
    plant_id: int
    disease_detected: bool
    disease_type: Optional[str] = None
    confidence: float = Field(..., ge=0, le=1)
    health_status: HealthStatus
    recommendations: List[str]
    timestamp: datetime

# Alert Schemas
class AlertCreate(BaseModel):
    """Schema for creating an alert"""
    plant_id: int
    title: str
    description: str
    severity: SeverityLevel
    alert_type: str  # "disease", "sensor", "combined"

class AlertResponse(AlertCreate):
    """Schema for alert response"""
    id: int
    is_resolved: bool = False
    created_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Trend Analysis Schemas
class HealthTrend(BaseModel):
    """Schema for health trend data"""
    date: datetime
    avg_health_score: float
    sensor_avg: dict
    alert_count: int

class PlantTrendResponse(BaseModel):
    """Schema for plant trends"""
    plant_id: int
    trends: List[HealthTrend]
    overall_health_score: float

# Batch Analysis
class BatchAnalysisRequest(BaseModel):
    """Schema for batch analysis of multiple plants"""
    plant_ids: List[int]
    include_trends: bool = False
    days: int = 7

class BatchAnalysisResponse(BaseModel):
    """Schema for batch analysis response"""
    plants_analyzed: int
    healthy_count: int
    dehydrated_count: int
    diseased_count: int
    alerts_generated: int
    timestamp: datetime

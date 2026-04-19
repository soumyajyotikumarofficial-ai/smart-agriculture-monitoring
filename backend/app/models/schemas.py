from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime

class InputSource(str, Enum):
    """Data input source enumeration"""
    USER = "USER"
    RPI = "RPI"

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
    plant_id: str = Field(..., min_length=1, max_length=50)
    plant_name: Optional[str] = Field(None, max_length=100)

class PlantResponse(PlantCreate):
    """Schema for plant response"""
    created_on: datetime
    updated_on: Optional[datetime] = None

    class Config:
        from_attributes = True

# Sensor Data Schemas
class SensorDataCreate(BaseModel):
    """Schema for sensor data"""
    plant_id: str = Field(..., min_length=1, max_length=50)
    temperature: float = Field(..., ge=-50, le=60)
    humidity: float = Field(..., ge=0, le=100)
    soil_moisture: float = Field(..., ge=0, le=100)
    input_source: InputSource
    disease_info: Optional[str] = Field(None, max_length=500)

class SensorDataOptional(BaseModel):
    """Schema for optional sensor data submission with plants"""
    temperature: Optional[float] = Field(None, ge=-50, le=60)
    humidity: Optional[float] = Field(None, ge=0, le=100)
    soil_moisture: Optional[float] = Field(None, ge=0, le=100)
    input_source: Optional[InputSource] = None
    disease_info: Optional[str] = Field(None, max_length=500)

class SensorDataResponse(SensorDataCreate):
    """Schema for sensor data response"""
    id: int
    created_on: datetime
    updated_on: Optional[datetime] = None

    class Config:
        from_attributes = True

class SensorDataBatchCreate(BaseModel):
    """Schema for batch sensor data input"""
    data: List[SensorDataCreate]

# Disease Analysis Schemas
class DiseaseAnalysisRequest(BaseModel):
    """Schema for disease analysis request"""
    plant_id: str
    image_data: Optional[str] = None  # Base64 encoded image
    sensor_data: Optional[SensorDataCreate] = None

class DiseaseAnalysisResponse(BaseModel):
    """Schema for disease analysis response"""
    plant_id: str
    disease_detected: bool
    disease_type: Optional[str] = None
    confidence: float = Field(..., ge=0, le=1)
    health_status: HealthStatus
    recommendations: List[str]
    timestamp: datetime

# Analysis Result Schemas (Output Table)
class AnalysisResultCreate(BaseModel):
    """Schema for creating analysis result"""
    plant_id: str
    health_status: HealthStatus
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    soil_moisture: Optional[float] = None
    input_source: Optional[str] = None
    health_score: Optional[float] = None
    confidence_score: Optional[float] = None
    detected_disease: Optional[str] = None
    watering_recommendation: Optional[str] = None
    fertilization_recommendation: Optional[str] = None
    pest_control_recommendation: Optional[str] = None
    general_care_tips: Optional[str] = None
    ai_provider: Optional[str] = None
    ai_model: Optional[str] = None
    processing_time_ms: Optional[int] = None

class AnalysisResultResponse(AnalysisResultCreate):
    """Schema for analysis result response"""
    id: int
    analysis_timestamp: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Alert Schemas
class AlertCreate(BaseModel):
    """Schema for creating an alert"""
    plant_id: str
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

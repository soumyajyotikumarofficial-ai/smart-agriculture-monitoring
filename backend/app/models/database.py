from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from app.models.schemas import InputSource, HealthStatus, SeverityLevel

Base = declarative_base()

class Plant(Base):
    __tablename__ = "plants"

    id = Column(Integer, primary_key=True, index=True)
    plant_id = Column(String(50), unique=True, nullable=False, index=True)
    plant_name = Column(String(100), nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_on = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

class SensorData(Base):
    __tablename__ = "sensor_data"

    id = Column(Integer, primary_key=True, index=True)
    plant_id = Column(String(50), ForeignKey("plants.plant_id"), nullable=False, index=True)
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    soil_moisture = Column(Float, nullable=False)
    input_source = Column(SQLEnum(InputSource), nullable=False)
    disease_info = Column(Text, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_on = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

class PlantAnalysisResult(Base):
    """AI Analysis results and remedies output table"""
    __tablename__ = "plant_analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    plant_id = Column(String(50), ForeignKey("plants.plant_id"), nullable=False, index=True)
    
    # Sensor reading data at time of analysis
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    soil_moisture = Column(Float, nullable=True)
    input_source = Column(String(20), nullable=True)
    
    # Health Analysis
    health_status = Column(SQLEnum(HealthStatus), nullable=False)
    health_score = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)
    detected_disease = Column(Text, nullable=True)
    
    # AI Recommendations
    watering_recommendation = Column(Text, nullable=True)
    fertilization_recommendation = Column(Text, nullable=True)
    pest_control_recommendation = Column(Text, nullable=True)
    general_care_tips = Column(Text, nullable=True)
    
    # AI Provider Info
    ai_provider = Column(String(50), nullable=True)  # 'GEMINI', 'GROQ', etc.
    ai_model = Column(String(100), nullable=True)
    processing_time_ms = Column(Integer, nullable=True)
    
    # Timestamps
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    plant_id = Column(String(50), ForeignKey("plants.plant_id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(SQLEnum(SeverityLevel), nullable=False)
    alert_type = Column(String(50), nullable=False)
    is_resolved = Column(Integer, default=0)  # SQLite doesn't have Boolean, use Integer
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
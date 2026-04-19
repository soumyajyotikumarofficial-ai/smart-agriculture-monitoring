"""
Service for storing and retrieving plant analysis results in Databricks
"""
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.models.database import Plant, SensorData
from config import get_db

class PlantAnalysisService:
    """Service for managing plant analysis results and remedies"""

    @staticmethod
    def store_analysis_result(
        db: Session,
        plant_id: str,
        sensor_data_id: int,
        health_status: str,
        confidence_score: Optional[float] = None,
        detected_disease: Optional[str] = None,
        watering_recommendation: Optional[str] = None,
        fertilization_recommendation: Optional[str] = None,
        pest_control_recommendation: Optional[str] = None,
        general_care_tips: Optional[str] = None,
        ai_provider: Optional[str] = None,
        ai_model_version: Optional[str] = None,
        processing_time_ms: Optional[int] = None
    ):
        """Store analysis result in the database"""

        # Get the sensor data for reference
        sensor_data = db.query(SensorData).filter(SensorData.id == sensor_data_id).first()
        if not sensor_data:
            raise ValueError(f"Sensor data with ID {sensor_data_id} not found")

        # For now, we'll store this in the existing SensorData table
        # In a full Databricks implementation, this would go to plant_analysis_results table
        sensor_data.disease_info = detected_disease or sensor_data.disease_info

        # You could add additional fields to SensorData model for analysis results
        # For now, we'll just update the disease_info field

        db.commit()
        return sensor_data

    @staticmethod
    def get_analysis_history(db: Session, plant_id: str, limit: int = 10) -> List[SensorData]:
        """Get analysis history for a plant"""
        return db.query(SensorData).filter(
            SensorData.plant_id == plant_id
        ).order_by(SensorData.created_on.desc()).limit(limit).all()

    @staticmethod
    def get_latest_analysis(db: Session, plant_id: str) -> Optional[SensorData]:
        """Get the latest analysis for a plant"""
        return db.query(SensorData).filter(
            SensorData.plant_id == plant_id
        ).order_by(SensorData.created_on.desc()).first()

    @staticmethod
    def generate_remedies_based_on_analysis(sensor_data: SensorData) -> dict:
        """Generate remedies based on sensor data analysis"""

        remedies = {
            "watering": "",
            "fertilization": "",
            "pest_control": "",
            "general_care": []
        }

        # Watering recommendations based on soil moisture
        if sensor_data.soil_moisture < 30:
            remedies["watering"] = "URGENT: Soil moisture is critically low. Water immediately with 500ml of water."
        elif sensor_data.soil_moisture < 50:
            remedies["watering"] = "Soil moisture is low. Water with 300ml of water today."
        elif sensor_data.soil_moisture > 80:
            remedies["watering"] = "Soil is overwatered. Reduce watering frequency."
        else:
            remedies["watering"] = "Soil moisture is optimal. Continue current watering schedule."

        # Temperature-based recommendations
        if sensor_data.temperature < 15:
            remedies["general_care"].append("Temperature is too low. Move plant to warmer location or use heating mat.")
        elif sensor_data.temperature > 35:
            remedies["general_care"].append("Temperature is too high. Move plant to shaded area or provide ventilation.")

        # Humidity recommendations
        if sensor_data.humidity < 40:
            remedies["general_care"].append("Humidity is low. Consider using a humidity tray or mister.")
        elif sensor_data.humidity > 80:
            remedies["general_care"].append("Humidity is very high. Ensure good air circulation to prevent fungal issues.")

        # Disease-specific recommendations
        if sensor_data.disease_info:
            if "leaf spot" in sensor_data.disease_info.lower():
                remedies["pest_control"] = "Leaf spot detected. Remove affected leaves and apply copper-based fungicide."
            elif "mildew" in sensor_data.disease_info.lower():
                remedies["pest_control"] = "Powdery mildew detected. Improve air circulation and apply sulfur-based fungicide."
            elif "aphid" in sensor_data.disease_info.lower():
                remedies["pest_control"] = "Aphid infestation detected. Use insecticidal soap or neem oil spray."
            else:
                remedies["pest_control"] = f"Issue detected: {sensor_data.disease_info}. Consult local agricultural extension service."

        # Fertilization recommendations (basic)
        remedies["fertilization"] = "Apply balanced NPK fertilizer (10-10-10) every 2-4 weeks during growing season."

        return remedies
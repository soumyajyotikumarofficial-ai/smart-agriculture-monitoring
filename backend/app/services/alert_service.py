from typing import List, Dict, Optional
from datetime import datetime
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class AlertSeverity(str, Enum):
    """Alert severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AlertService:
    """Service for managing and generating alerts"""
    
    def __init__(self):
        """Initialize alert service"""
        self.alerts: List[Dict] = []
    
    def generate_alerts(
        self,
        plant_id: int,
        sensor_analysis: Dict,
        disease_detected: bool = False,
        disease_type: Optional[str] = None,
        disease_confidence: float = 0.0
    ) -> List[Dict]:
        """
        Generate alerts based on sensor and disease analysis
        
        Args:
            plant_id: ID of the plant
            sensor_analysis: Analysis results from SensorAnalysisService
            disease_detected: Whether disease was detected
            disease_type: Type of disease if detected
            disease_confidence: Confidence of disease detection
            
        Returns:
            List of generated alerts
        """
        alerts = []
        
        # Check for critical moisture + disease combination
        if disease_detected and self._is_critical_moisture(sensor_analysis):
            alerts.append({
                "plant_id": plant_id,
                "severity": AlertSeverity.CRITICAL,
                "type": "combined",
                "title": "CRITICAL: Disease with severe dehydration",
                "description": f"Plant detected with {disease_type} "
                             f"({disease_confidence*100:.1f}% confidence) "
                             f"and critical moisture level "
                             f"({sensor_analysis['moisture']['value']:.1f}%)",
                "recommendations": [
                    "Water plant immediately",
                    "Apply appropriate fungicide/treatment",
                    "Isolate plant if possible",
                    "Monitor closely for disease progression"
                ]
            })
        
        # Disease-related alerts
        if disease_detected:
            severity = self._get_disease_severity(disease_confidence)
            alerts.append({
                "plant_id": plant_id,
                "severity": severity,
                "type": "disease",
                "title": f"Disease Detected: {disease_type.replace('_', ' ').title()}",
                "description": f"{disease_type.replace('_', ' ').title()} detected "
                             f"with {disease_confidence*100:.1f}% confidence",
                "recommendations": self._get_disease_recommendations(disease_type)
            })
        
        # Sensor-related alerts
        sensor_alerts = self._check_sensor_thresholds(plant_id, sensor_analysis)
        alerts.extend(sensor_alerts)
        
        return alerts
    
    def _is_critical_moisture(self, sensor_analysis: Dict) -> bool:
        """Check if moisture level is critical"""
        moisture_status = sensor_analysis["moisture"]["status"]
        return moisture_status == "critical_dehydration"
    
    def _get_disease_severity(self, confidence: float) -> AlertSeverity:
        """Determine severity based on disease confidence"""
        if confidence >= 0.85:
            return AlertSeverity.CRITICAL
        elif confidence >= 0.75:
            return AlertSeverity.HIGH
        elif confidence >= 0.65:
            return AlertSeverity.MEDIUM
        else:
            return AlertSeverity.LOW
    
    def _get_disease_recommendations(self, disease_type: str) -> List[str]:
        """Get treatment recommendations for disease"""
        recommendations_map = {
            "powdery_mildew": [
                "Apply sulfur dust or neem oil spray",
                "Increase air circulation",
                "Reduce plant-to-plant contact",
                "Treat weekly until resolved"
            ],
            "leaf_blight": [
                "Remove infected leaves immediately",
                "Apply copper fungicide",
                "Avoid overhead watering",
                "Monitor for disease spread"
            ],
            "rust": [
                "Apply sulfur-based fungicide",
                "Remove infected leaves",
                "Improve air flow around plant",
                "Water at soil level only"
            ],
            "mosaic_virus": [
                "Isolate plant immediately",
                "Disinfect all tools and hands",
                "Remove severely infected leaves",
                "Control aphid vectors"
            ],
            "early_blight": [
                "Remove affected lower leaves",
                "Apply fungicide (copper or chlorothalonil)",
                "Ensure proper plant spacing",
                "Improve soil drainage"
            ],
            "late_blight": [
                "Apply copper or mancozeb fungicide",
                "Remove infected plant material",
                "Ensure excellent drainage",
                "Avoid overhead watering"
            ]
        }
        
        return recommendations_map.get(
            disease_type,
            [
                "Consult an expert about this disease",
                "Isolate plant from others",
                "Monitor closely for progression",
                "Consider professional treatment"
            ]
        )
    
    def _check_sensor_thresholds(
        self,
        plant_id: int,
        sensor_analysis: Dict
    ) -> List[Dict]:
        """Check sensor thresholds and generate alerts"""
        alerts = []
        
        # Temperature alert
        temp_analysis = sensor_analysis["temperature"]
        if temp_analysis["status"] == "too_hot" and temp_analysis["score"] < 50:
            alerts.append({
                "plant_id": plant_id,
                "severity": AlertSeverity.HIGH,
                "type": "sensor",
                "title": "Critical Temperature Alert",
                "description": f"Temperature is critically high "
                             f"({temp_analysis['value']:.1f}°C)",
                "recommendations": [
                    "Move plant to shaded location immediately",
                    "Increase watering",
                    "Mist plant regularly",
                    "Ensure good air circulation"
                ]
            })
        elif temp_analysis["status"] == "too_hot":
            alerts.append({
                "plant_id": plant_id,
                "severity": AlertSeverity.MEDIUM,
                "type": "sensor",
                "title": "High Temperature Warning",
                "description": f"Temperature is elevated "
                             f"({temp_analysis['value']:.1f}°C)",
                "recommendations": [
                    "Provide some shade",
                    "Increase watering frequency",
                    "Improve air circulation"
                ]
            })
        
        # Humidity alert
        humidity_analysis = sensor_analysis["humidity"]
        if humidity_analysis["status"] == "too_humid" and humidity_analysis["score"] < 40:
            alerts.append({
                "plant_id": plant_id,
                "severity": AlertSeverity.MEDIUM,
                "type": "sensor",
                "title": "High Humidity Alert",
                "description": f"Humidity is very high "
                             f"({humidity_analysis['value']:.1f}%), "
                             f"promoting fungal growth",
                "recommendations": [
                    "Increase air circulation",
                    "Space plants further apart",
                    "Water at soil level only",
                    "Remove lower leaves to improve airflow"
                ]
            })
        
        # pH alert
        ph_analysis = sensor_analysis["ph"]
        if ph_analysis["score"] < 60:
            alerts.append({
                "plant_id": plant_id,
                "severity": AlertSeverity.LOW,
                "type": "sensor",
                "title": "pH Balance Alert",
                "description": f"Soil pH is not optimal (pH: {ph_analysis['value']:.1f})",
                "recommendations": [
                    "Add appropriate pH adjusting agent",
                    "Test soil regularly",
                    "Consider partial soil replacement",
                    "Consult fertilizer application guide"
                ]
            })
        
        # Light alert
        light_analysis = sensor_analysis["light"]
        if light_analysis["status"] == "insufficient":
            alerts.append({
                "plant_id": plant_id,
                "severity": AlertSeverity.LOW,
                "type": "sensor",
                "title": "Insufficient Light",
                "description": f"Light intensity is too low "
                             f"({light_analysis['value']:.0f} lux)",
                "recommendations": [
                    "Move plant to brighter location",
                    "Use grow lights if indoors",
                    "Keep leaves clean for better light absorption",
                    "Prune dense foliage to expose leaves"
                ]
            })
        
        # Nutrient alerts
        if "nutrients" in sensor_analysis:
            nutrients = sensor_analysis["nutrients"]
            if nutrients["deficiencies"]:
                alerts.append({
                    "plant_id": plant_id,
                    "severity": AlertSeverity.MEDIUM,
                    "type": "sensor",
                    "title": f"Nutrient Deficiency: {', '.join(nutrients['deficiencies'])}",
                    "description": f"Plant is deficient in {', '.join(nutrients['deficiencies'])}",
                    "recommendations": [
                        "Apply balanced NPK fertilizer",
                        "Follow fertilizer directions carefully",
                        "Water well after fertilizing",
                        "Monitor plant for improvement"
                    ]
                })
        
        return alerts
    
    def get_all_alerts(self) -> List[Dict]:
        """Get all active alerts"""
        return self.alerts
    
    def clear_resolved_alerts(self):
        """Clear resolved alerts"""
        self.alerts = [a for a in self.alerts if not a.get("resolved", False)]
    
    def resolve_alert(self, alert_id: int):
        """Mark alert as resolved"""
        for alert in self.alerts:
            if alert.get("id") == alert_id:
                alert["resolved"] = True
                alert["resolved_at"] = datetime.now().isoformat()
                break

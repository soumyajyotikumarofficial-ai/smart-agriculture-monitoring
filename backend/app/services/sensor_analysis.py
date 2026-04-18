from typing import Dict, Tuple
from enum import Enum
import logging
from config import settings

logger = logging.getLogger(__name__)

class SensorAnalysisService:
    """Service for analyzing sensor data and determining plant health"""
    
    def __init__(self):
        """Initialize sensor analysis service"""
        self.moisture_optimal_min = settings.MOISTURE_OPTIMAL_MIN
        self.moisture_optimal_max = settings.MOISTURE_OPTIMAL_MAX
        self.moisture_dehydrated = settings.MOISTURE_DEHYDRATED
        
        self.temperature_optimal_min = settings.TEMPERATURE_OPTIMAL_MIN
        self.temperature_optimal_max = settings.TEMPERATURE_OPTIMAL_MAX
        
        self.ph_optimal_min = settings.PH_OPTIMAL_MIN
        self.ph_optimal_max = settings.PH_OPTIMAL_MAX
        
        self.light_optimal_min = settings.LIGHT_OPTIMAL_MIN
        self.light_optimal_max = settings.LIGHT_OPTIMAL_MAX
    
    def analyze_sensors(self, sensor_data: Dict) -> Tuple[float, Dict, str]:
        """
        Analyze sensor data and return health score and status
        
        Args:
            sensor_data: Dictionary with sensor readings
            
        Returns:
            Tuple of (health_score, analysis_details, status_string)
        """
        analysis = {
            "moisture": self._analyze_moisture(sensor_data["moisture"]),
            "temperature": self._analyze_temperature(sensor_data["temperature"]),
            "humidity": self._analyze_humidity(sensor_data["humidity"]),
            "ph": self._analyze_ph(sensor_data["ph"]),
            "light": self._analyze_light(sensor_data["light_intensity"]),
        }
        
        # Add nutrient analysis if available
        if "nitrogen" in sensor_data and sensor_data["nitrogen"] is not None:
            analysis["nutrients"] = self._analyze_nutrients(
                sensor_data.get("nitrogen"),
                sensor_data.get("phosphorus"),
                sensor_data.get("potassium"),
            )
        
        # Calculate overall health score
        health_score = self._calculate_health_score(analysis)
        
        # Determine status
        status = self._determine_status(sensor_data["moisture"], health_score)
        
        return health_score, analysis, status
    
    def _analyze_moisture(self, moisture: float) -> Dict:
        """Analyze soil moisture level"""
        if moisture >= self.moisture_optimal_min and \
           moisture <= self.moisture_optimal_max:
            status = "optimal"
            score = 100.0
        elif moisture < self.moisture_dehydrated:
            status = "critical_dehydration"
            score = max(0, 100 - (self.moisture_dehydrated - moisture) * 10)
        elif moisture < self.moisture_optimal_min:
            status = "low"
            score = 70 + (moisture - self.moisture_dehydrated) * 2
        else:
            status = "over_watered"
            score = 100 - (moisture - self.moisture_optimal_max) * 5
        
        return {
            "value": moisture,
            "status": status,
            "score": max(0, min(100, score)),
            "unit": "%"
        }
    
    def _analyze_temperature(self, temperature: float) -> Dict:
        """Analyze temperature"""
        if temperature >= self.temperature_optimal_min and \
           temperature <= self.temperature_optimal_max:
            status = "optimal"
            score = 100.0
        elif temperature < self.temperature_optimal_min:
            status = "too_cold"
            diff = self.temperature_optimal_min - temperature
            score = 100 - (diff * 5)
        else:
            status = "too_hot"
            diff = temperature - self.temperature_optimal_max
            score = 100 - (diff * 4)
        
        return {
            "value": temperature,
            "status": status,
            "score": max(0, min(100, score)),
            "unit": "°C"
        }
    
    def _analyze_humidity(self, humidity: float) -> Dict:
        """Analyze humidity levels"""
        if humidity >= 40 and humidity <= 60:
            status = "optimal"
            score = 100.0
        elif humidity < 30:
            status = "too_dry"
            score = 100 - (30 - humidity) * 3
        elif humidity > 70:
            status = "too_humid"
            score = 100 - (humidity - 70) * 2
        else:
            status = "acceptable"
            score = 90.0
        
        return {
            "value": humidity,
            "status": status,
            "score": max(0, min(100, score)),
            "unit": "%"
        }
    
    def _analyze_ph(self, ph: float) -> Dict:
        """Analyze soil pH"""
        if ph >= self.ph_optimal_min and ph <= self.ph_optimal_max:
            status = "optimal"
            score = 100.0
        elif ph < self.ph_optimal_min:
            status = "too_acidic"
            diff = self.ph_optimal_min - ph
            score = 100 - (diff * 10)
        else:
            status = "too_alkaline"
            diff = ph - self.ph_optimal_max
            score = 100 - (diff * 10)
        
        return {
            "value": ph,
            "status": status,
            "score": max(0, min(100, score)),
            "unit": "pH"
        }
    
    def _analyze_light(self, light_intensity: float) -> Dict:
        """Analyze light intensity"""
        if light_intensity >= self.light_optimal_min and \
           light_intensity <= self.light_optimal_max:
            status = "optimal"
            score = 100.0
        elif light_intensity < self.light_optimal_min:
            status = "insufficient"
            ratio = light_intensity / self.light_optimal_min
            score = 100 * ratio
        else:
            status = "excessive"
            # Allow up to 50% over optimal
            ratio = min(1.5, light_intensity / self.light_optimal_max)
            score = 100 - (max(0, ratio - 1) * 20)
        
        return {
            "value": light_intensity,
            "status": status,
            "score": max(0, min(100, score)),
            "unit": "lux"
        }
    
    def _analyze_nutrients(
        self,
        nitrogen: float = None,
        phosphorus: float = None,
        potassium: float = None
    ) -> Dict:
        """Analyze nutrient levels (NPK)"""
        npk_levels = {
            "nitrogen": nitrogen,
            "phosphorus": phosphorus,
            "potassium": potassium,
        }
        
        # Optimal ranges (example values, can be adjusted per crop)
        optimal_ranges = {
            "nitrogen": (200, 300),      # ppm
            "phosphorus": (30, 60),       # ppm
            "potassium": (150, 250),      # ppm
        }
        
        individual_scores = []
        deficiencies = []
        
        for nutrient, value in npk_levels.items():
            if value is None:
                continue
            
            min_val, max_val = optimal_ranges[nutrient]
            
            if value < min_val:
                score = (value / min_val) * 100
                deficiencies.append(f"Low {nutrient}")
            elif value > max_val:
                score = 100 - ((value - max_val) / max_val) * 20
            else:
                score = 100.0
            
            individual_scores.append(max(0, min(100, score)))
        
        avg_score = sum(individual_scores) / len(individual_scores) \
            if individual_scores else 100.0
        
        return {
            "values": npk_levels,
            "score": avg_score,
            "deficiencies": deficiencies,
            "unit": "ppm"
        }
    
    def _calculate_health_score(self, analysis: Dict) -> float:
        """Calculate overall health score from sensor analysis"""
        scores = []
        weights = {
            "moisture": 0.35,
            "temperature": 0.25,
            "humidity": 0.15,
            "ph": 0.15,
            "light": 0.10,
        }
        
        for sensor, weight in weights.items():
            if sensor in analysis:
                score = analysis[sensor].get("score", 100)
                scores.append(score * weight)
        
        if "nutrients" in analysis:
            # Nutrients have lower overall impact but still matter
            nutrient_score = analysis["nutrients"].get("score", 100)
            # Reduce impact to 5% if nutrients are monitored
            scores = [s * 0.95 for s in scores[:-1]] + \
                    [scores[-1]] + [nutrient_score * 0.05]
        
        return sum(scores)
    
    def _determine_status(self, moisture: float, health_score: float) -> str:
        """Determine plant health status"""
        if moisture < self.moisture_dehydrated:
            return "dehydrated"
        elif health_score >= 80:
            return "healthy"
        elif health_score >= 50:
            return "stressed"
        else:
            return "critical"
    
    def get_sensor_recommendations(self, analysis: Dict) -> list:
        """Generate recommendations based on sensor analysis"""
        recommendations = []
        
        # Moisture recommendations
        moisture_status = analysis["moisture"]["status"]
        if moisture_status == "critical_dehydration":
            recommendations.append("URGENT: Water plant immediately!")
        elif moisture_status == "low":
            recommendations.append("Increase watering frequency")
        elif moisture_status == "over_watered":
            recommendations.append("Reduce watering frequency to prevent root rot")
        
        # Temperature recommendations
        temp_status = analysis["temperature"]["status"]
        if temp_status == "too_hot":
            recommendations.append("Provide shade or relocate plant")
        elif temp_status == "too_cold":
            recommendations.append("Move plant to warmer location or use heat source")
        
        # Humidity recommendations
        humidity_status = analysis["humidity"]["status"]
        if humidity_status == "too_dry":
            recommendations.append("Increase humidity (mist plant or use humidifier)")
        elif humidity_status == "too_humid":
            recommendations.append("Improve air circulation to reduce humidity")
        
        # Nutrient recommendations
        if "nutrients" in analysis and analysis["nutrients"]["deficiencies"]:
            deficiencies = analysis["nutrients"]["deficiencies"]
            recommendations.append(f"Nutrient deficiencies detected: {', '.join(deficiencies)}")
            recommendations.append("Consider applying balanced fertilizer")
        
        return recommendations if recommendations else ["Plant conditions are good"]

"""
Service for generating mock plant and sensor data for testing and demo purposes
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict
from app.models.schemas import HealthStatus

class MockDataGenerator:
    """Generate realistic mock plant and sensor data"""
    
    PLANT_SPECIES = [
        "Tomato", "Carrot", "Lettuce", "Corn", "Wheat",
        "Strawberry", "Apple", "Mango", "Banana", "Potato"
    ]
    
    LOCATIONS = [
        "Field A", "Field B", "Greenhouse 1", "Greenhouse 2",
        "Urban Farm", "Orchard 1", "Orchard 2", "Hydroponics Lab"
    ]
    
    SOIL_TYPES = [
        "Loamy", "Sandy", "Clay", "Silty", "Peaty"
    ]

    @staticmethod
    def generate_random_plants(count: int = 5) -> List[Dict]:
        """Generate random plant data"""
        plants = []
        for i in range(1, count + 1):
            plant = {
                "id": i,
                "name": f"{random.choice(MockDataGenerator.PLANT_SPECIES)}_{i}",
                "species": random.choice(MockDataGenerator.PLANT_SPECIES),
                "variety": f"Variety {chr(65 + random.randint(0, 5))}",
                "location": random.choice(MockDataGenerator.LOCATIONS),
                "soil_type": random.choice(MockDataGenerator.SOIL_TYPES),
                "planting_date": (datetime.now() - timedelta(days=random.randint(30, 180))).isoformat(),
                "current_health_status": random.choice(["healthy", "dehydrated", "diseased"]),
                "created_at": (datetime.now() - timedelta(days=random.randint(1, 90))).isoformat(),
                "updated_at": datetime.now().isoformat(),
            }
            plants.append(plant)
        return plants

    @staticmethod
    def generate_sensor_data(plant_id: int, days: int = 7, health_type: str = "healthy") -> List[Dict]:
        """Generate sensor data for a plant over multiple days
        
        Args:
            plant_id: Plant ID
            days: Number of days of data to generate
            health_type: Type of health data - 'healthy', 'dehydrated', or 'diseased'
        """
        sensor_readings = []
        base_time = datetime.now()
        
        for day in range(days):
            for hour in range(0, 24, 6):  # 4 readings per day
                timestamp = base_time - timedelta(days=days-day, hours=hour)
                
                # Adjust sensor ranges based on plant health type
                if health_type == "dehydrated":
                    moisture = random.uniform(15, 35)  # Low moisture
                    temperature = random.uniform(28, 38)  # Higher temp
                    humidity = random.uniform(25, 50)  # Low humidity
                    light = random.uniform(400, 800)
                elif health_type == "diseased":
                    moisture = random.uniform(70, 90)  # High moisture (fungal risk)
                    temperature = random.uniform(10, 18)  # Low temp
                    humidity = random.uniform(75, 95)  # Very high humidity
                    light = random.uniform(100, 300)  # Low light
                else:  # healthy (default)
                    moisture = random.uniform(45, 75)  # Optimal
                    temperature = random.uniform(18, 28)  # Optimal
                    humidity = random.uniform(50, 75)  # Optimal
                    light = random.uniform(400, 900)
                
                reading = {
                    "plant_id": plant_id,
                    "timestamp": timestamp.isoformat(),
                    "moisture": moisture,
                    "temperature": temperature,
                    "humidity": humidity,
                    "ph": random.uniform(6.0, 7.5),
                    "light_intensity": light,
                    "nitrogen": random.uniform(100, 500),
                    "phosphorus": random.uniform(20, 100),
                    "potassium": random.uniform(100, 400),
                }
                sensor_readings.append(reading)
        
        return sensor_readings

    @staticmethod
    def analyze_plant_health(sensor_data: List[Dict]) -> Dict:
        """Analyze plant health based on sensor data"""
        if not sensor_data:
            return {"status": "unknown", "score": 0, "issues": []}
        
        # Calculate averages
        avg_moisture = sum(s["moisture"] for s in sensor_data) / len(sensor_data)
        avg_temp = sum(s["temperature"] for s in sensor_data) / len(sensor_data)
        avg_humidity = sum(s["humidity"] for s in sensor_data) / len(sensor_data)
        avg_ph = sum(s["ph"] for s in sensor_data) / len(sensor_data)
        avg_light = sum(s["light_intensity"] for s in sensor_data) / len(sensor_data)
        
        score = 100
        issues = []
        
        # Check moisture levels (optimal: 40-70%)
        if avg_moisture < 30:
            score -= 30
            issues.append("Low moisture - Plant may be dehydrated")
        elif avg_moisture > 80:
            score -= 20
            issues.append("High moisture - Risk of root rot")
        
        # Check temperature (optimal: 18-28°C)
        if avg_temp < 10:
            score -= 25
            issues.append("Temperature too low - Growth may be stunted")
        elif avg_temp > 35:
            score -= 25
            issues.append("Temperature too high - Heat stress")
        
        # Check humidity (optimal: 50-70%)
        if avg_humidity < 30:
            score -= 15
            issues.append("Low humidity - Plant may dry out")
        elif avg_humidity > 85:
            score -= 15
            issues.append("High humidity - Risk of fungal diseases")
        
        # Check pH (optimal: 6.0-7.0)
        if avg_ph < 5.5 or avg_ph > 7.5:
            score -= 20
            issues.append("pH imbalance - Nutrient uptake may be affected")
        
        # Check light (optimal: 300-1000 lux)
        if avg_light < 200:
            score -= 20
            issues.append("Insufficient light - Plant may become leggy")
        
        # Determine health status
        if score >= 80:
            status = "healthy"
        elif score >= 50:
            status = "dehydrated"
        else:
            status = "diseased"
        
        return {
            "health_status": status,
            "health_score": max(0, score),
            "metrics": {
                "moisture": round(avg_moisture, 2),
                "temperature": round(avg_temp, 2),
                "humidity": round(avg_humidity, 2),
                "ph": round(avg_ph, 2),
                "light_intensity": round(avg_light, 2),
            },
            "issues": issues,
            "recommendation": get_recommendation(status, issues)
        }

def get_recommendation(status: str, issues: List[str]) -> str:
    """Get care recommendation based on plant status"""
    if status == "healthy":
        return "Plant is thriving! Continue current care routine."
    elif status == "dehydrated":
        return "Increase watering frequency. Check soil moisture regularly."
    else:
        return "Immediate intervention needed. Review all parameters and consider isolating plant."

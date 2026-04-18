"""
Service for fetching real plant and sensor data from free APIs
Uses OpenWeatherMap for weather data and generates realistic plant monitoring data
"""
import random
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False

class RealDataService:
    """Fetch real plant data from APIs"""
    
    OPENWEATHER_API_KEY = "demo"  # Use demo key, user can add their own
    OPENWEATHER_FREE_URL = "https://api.openweathermap.org/data/2.5/weather"
    
    # Sample locations for plant monitoring (expanded list for more variety)
    SAMPLE_LOCATIONS = [
        {"name": "Tomato Farm - California", "lat": 37.7749, "lon": -122.4194},
        {"name": "Wheat Field - Kansas", "lat": 39.0473, "lon": -98.2756},
        {"name": "Apple Orchard - Washington", "lat": 47.7511, "lon": -120.7401},
        {"name": "Corn Field - Iowa", "lat": 41.8781, "lon": -93.0977},
        {"name": "Strawberry Farm - Florida", "lat": 28.2949, "lon": -81.7627},
        {"name": "Lettuce Greenhouse - Arizona", "lat": 34.7298, "lon": -111.4312},
        {"name": "Carrot Field - Oregon", "lat": 44.9429, "lon": -123.3351},
        {"name": "Potato Farm - Idaho", "lat": 45.5231, "lon": -112.6789},
        {"name": "Pepper Farm - Texas", "lat": 31.7683, "lon": -97.4922},
        {"name": "Cucumber Greenhouse - Michigan", "lat": 42.7335, "lon": -84.5555},
        {"name": "Spinach Field - Delaware", "lat": 39.1582, "lon": -75.5244},
        {"name": "Kale Farm - New Jersey", "lat": 40.7128, "lon": -74.0060},
        {"name": "Broccoli Field - Georgia", "lat": 34.4072, "lon": -82.9001},
    ]
    
    PLANT_SPECIES = {
        "Tomato": {"optimal_temp": 25, "optimal_moisture": 60, "optimal_humidity": 65},
        "Wheat": {"optimal_temp": 18, "optimal_moisture": 50, "optimal_humidity": 55},
        "Apple": {"optimal_temp": 15, "optimal_moisture": 55, "optimal_humidity": 60},
        "Corn": {"optimal_temp": 20, "optimal_moisture": 65, "optimal_humidity": 70},
        "Strawberry": {"optimal_temp": 22, "optimal_moisture": 70, "optimal_humidity": 75},
    }

    @staticmethod
    async def fetch_weather_data(lat: float, lon: float, api_key: str = None) -> Optional[Dict]:
        """Fetch real weather data from OpenWeatherMap"""
        if not AIOHTTP_AVAILABLE:
            return None
        
        if api_key is None:
            api_key = RealDataService.OPENWEATHER_API_KEY
        
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    "lat": lat,
                    "lon": lon,
                    "units": "metric",
                    "appid": api_key
                }
                async with session.get(RealDataService.OPENWEATHER_FREE_URL, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    return None
        except (asyncio.TimeoutError, Exception) as e:
            print(f"Error fetching weather data: {e}")
            return None

    @staticmethod
    def parse_weather_to_sensor_data(weather_data: Dict, plant_id: int) -> Dict:
        """Convert OpenWeatherMap data to sensor readings format"""
        if not weather_data:
            return None
        
        main = weather_data.get("main", {})
        
        # Convert weather data to sensor readings
        sensor_data = {
            "plant_id": plant_id,
            "timestamp": datetime.fromtimestamp(weather_data.get("dt", 0)).isoformat(),
            "temperature": round(main.get("temp", 20), 2),
            "humidity": round(main.get("humidity", 60), 2),
            "moisture": round(max(40, main.get("humidity", 60) - random.uniform(0, 20)), 2),  # Derived from humidity
            "ph": round(random.uniform(6.0, 7.5), 2),  # pH not available from weather API
            "light_intensity": round(random.uniform(300, 800), 2),  # Light estimated based on cloud coverage
            "nitrogen": round(random.uniform(150, 350), 2),
            "phosphorus": round(random.uniform(30, 80), 2),
            "potassium": round(random.uniform(150, 350), 2),
        }
        
        # Adjust light based on clouds
        clouds = weather_data.get("clouds", {}).get("all", 50)
        sensor_data["light_intensity"] = round((1 - clouds/100) * 800 + random.uniform(0, 100), 2)
        
        return sensor_data

    @staticmethod
    async def generate_real_plants_with_data(api_key: str = None, count: int = 12, health_type: str = None) -> Dict:
        """Generate realistic plants using real API data
        
        Args:
            api_key: OpenWeatherMap API key
            count: Number of plants to generate
            health_type: Optional - specific health type ('healthy', 'dehydrated', 'diseased')
        """
        if api_key is None:
            api_key = RealDataService.OPENWEATHER_API_KEY
        
        plants = []
        species_list = list(RealDataService.PLANT_SPECIES.keys())
        
        # Distribute health types if not specified
        health_types = []
        if health_type:
            health_types = [health_type] * count
        else:
            healthy_count = max(1, count // 2)
            dehydrated_count = max(1, count // 4)
            diseased_count = count - healthy_count - dehydrated_count
            health_types.extend(["healthy"] * healthy_count)
            health_types.extend(["dehydrated"] * dehydrated_count)
            health_types.extend(["diseased"] * diseased_count)
        
        for i, location in enumerate(RealDataService.SAMPLE_LOCATIONS[:count]):
            plant_id = i + 1
            species = species_list[i % len(species_list)]
            current_health_type = health_types[i % len(health_types)]
            
            # Fetch real weather data
            weather_data = await RealDataService.fetch_weather_data(
                location["lat"], 
                location["lon"], 
                api_key
            )
            
            # Create plant record
            plant = {
                "id": plant_id,
                "name": f"{species}_{plant_id}",
                "species": species,
                "variety": f"Variety {chr(65 + random.randint(0, 3))}",
                "location": location["name"],
                "soil_type": random.choice(["Loamy", "Sandy", "Clay", "Silty"]),
                "planting_date": (datetime.now() - timedelta(days=random.randint(30, 120))).isoformat(),
                "current_health_status": "healthy",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "latitude": location["lat"],
                "longitude": location["lon"],
                "api_location": location["name"],
            }
            
            # Generate sensor readings based on health type
            sensor_readings = []
            
            # Adjust API data based on health type
            if weather_data and current_health_type != "healthy":
                adjusted_weather = weather_data.copy()
                main = adjusted_weather.get("main", {}).copy()
                
                if current_health_type == "dehydrated":
                    # Lower humidity, higher temp
                    main["humidity"] = max(0, main.get("humidity", 60) - 30)
                    main["temp"] = main.get("temp", 20) + 8
                elif current_health_type == "diseased":
                    # High humidity, low temp
                    main["humidity"] = min(100, main.get("humidity", 60) + 25)
                    main["temp"] = main.get("temp", 20) - 5
                
                adjusted_weather["main"] = main
                sensor_data = RealDataService.parse_weather_to_sensor_data(adjusted_weather, plant_id)
                if sensor_data:
                    sensor_readings.append(sensor_data)
            elif weather_data:
                sensor_data = RealDataService.parse_weather_to_sensor_data(weather_data, plant_id)
                if sensor_data:
                    sensor_readings.append(sensor_data)
            
            # Generate 7 days of readings
            if not sensor_readings:
                for day in range(7):
                    for hour in [0, 6, 12, 18]:
                        if current_health_type == "dehydrated":
                            reading = {
                                "plant_id": plant_id,
                                "timestamp": (datetime.now() - timedelta(days=7-day, hours=hour)).isoformat(),
                                "temperature": round(random.uniform(28, 38), 2),
                                "humidity": round(random.uniform(25, 50), 2),
                                "moisture": round(random.uniform(15, 35), 2),
                                "ph": round(random.uniform(6.0, 7.5), 2),
                                "light_intensity": round(random.uniform(300, 800), 2),
                                "nitrogen": round(random.uniform(100, 500), 2),
                                "phosphorus": round(random.uniform(20, 100), 2),
                                "potassium": round(random.uniform(100, 400), 2),
                            }
                        elif current_health_type == "diseased":
                            reading = {
                                "plant_id": plant_id,
                                "timestamp": (datetime.now() - timedelta(days=7-day, hours=hour)).isoformat(),
                                "temperature": round(random.uniform(10, 18), 2),
                                "humidity": round(random.uniform(75, 95), 2),
                                "moisture": round(random.uniform(70, 90), 2),
                                "ph": round(random.uniform(6.0, 7.5), 2),
                                "light_intensity": round(random.uniform(100, 300), 2),
                                "nitrogen": round(random.uniform(100, 500), 2),
                                "phosphorus": round(random.uniform(20, 100), 2),
                                "potassium": round(random.uniform(100, 400), 2),
                            }
                        else:
                            reading = {
                                "plant_id": plant_id,
                                "timestamp": (datetime.now() - timedelta(days=7-day, hours=hour)).isoformat(),
                                "temperature": round(random.uniform(15, 30), 2),
                                "humidity": round(random.uniform(40, 85), 2),
                                "moisture": round(random.uniform(35, 75), 2),
                                "ph": round(random.uniform(6.0, 7.5), 2),
                                "light_intensity": round(random.uniform(200, 900), 2),
                                "nitrogen": round(random.uniform(100, 500), 2),
                                "phosphorus": round(random.uniform(20, 100), 2),
                                "potassium": round(random.uniform(100, 400), 2),
                            }
                        sensor_readings.append(reading)
            else:
                # If we got real data, create 7 days of readings based on it
                base_reading = sensor_readings[0]
                for day in range(7):
                    for hour in [0, 6, 12, 18]:
                        reading = base_reading.copy()
                        reading["timestamp"] = (datetime.now() - timedelta(days=7-day, hours=hour)).isoformat()
                        # Add variation based on health type
                        if current_health_type == "dehydrated":
                            reading["temperature"] = round(reading["temperature"] + random.uniform(3, 8), 2)
                            reading["humidity"] = round(max(0, reading["humidity"] - random.uniform(10, 20)), 2)
                            reading["moisture"] = round(max(0, reading.get("moisture", 50) - random.uniform(20, 30)), 2)
                        elif current_health_type == "diseased":
                            reading["temperature"] = round(reading["temperature"] - random.uniform(5, 10), 2)
                            reading["humidity"] = round(min(100, reading["humidity"] + random.uniform(10, 20)), 2)
                            reading["moisture"] = round(min(100, reading.get("moisture", 50) + random.uniform(20, 30)), 2)
                        else:
                            reading["temperature"] = round(reading["temperature"] + random.uniform(-2, 2), 2)
                            reading["humidity"] = round(min(100, max(0, reading["humidity"] + random.uniform(-5, 5))), 2)
                            reading["moisture"] = round(min(100, max(0, reading.get("moisture", 50) + random.uniform(-5, 5))), 2)
                        sensor_readings.append(reading)
            
            plants.append({
                "plant": plant,
                "sensor_readings": sensor_readings,
                "api_data": weather_data,
                "data_source": "OpenWeatherMap API" if weather_data else "Simulated"
            })
        
        return {
            "message": f"Generated {len(plants)} plants using real API data",
            "plants": plants,
            "note": "Using free tier API. For production, add your OpenWeatherMap API key.",
            "api_key_info": "Get free API key at: https://openweathermap.org/api"
        }

    @staticmethod
    async def refresh_plant_data(plant_id: int, latitude: float, longitude: float, api_key: str = None) -> Optional[Dict]:
        """Refresh sensor data for a plant from API"""
        if api_key is None:
            api_key = RealDataService.OPENWEATHER_API_KEY
        
        weather_data = await RealDataService.fetch_weather_data(latitude, longitude, api_key)
        
        if weather_data:
            sensor_data = RealDataService.parse_weather_to_sensor_data(weather_data, plant_id)
            return {
                "sensor_data": sensor_data,
                "api_data": weather_data,
                "data_source": "OpenWeatherMap API",
                "timestamp": datetime.now().isoformat()
            }
        
        return None

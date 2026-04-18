from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from app.models.schemas import PlantCreate, PlantResponse, SensorDataCreate, SensorDataResponse
from datetime import datetime
from app.services.mock_data_service import MockDataGenerator
from app.services.real_data_service import RealDataService
from app.services.ai_analysis_service import AIAnalysisService

router = APIRouter(prefix="/api/plants", tags=["plants"])

# In-memory storage (replace with database in production)
plants_db = {}
sensor_data_db = {}
plant_counter = 0

@router.get("/", response_model=List[PlantResponse])
async def get_plants():
    """Get all monitored plants"""
    return list(plants_db.values())

@router.post("/", response_model=PlantResponse)
async def create_plant(plant: PlantCreate):
    """Register a new plant for monitoring"""
    global plant_counter
    plant_counter += 1
    
    plant_data = {
        "id": plant_counter,
        **plant.dict(),
        "current_health_status": "healthy",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    
    plants_db[plant_counter] = plant_data
    return plant_data

@router.get("/{plant_id}", response_model=PlantResponse)
async def get_plant(plant_id: int):
    """Get specific plant details"""
    if plant_id not in plants_db:
        raise HTTPException(status_code=404, detail="Plant not found")
    return plants_db[plant_id]

@router.put("/{plant_id}", response_model=PlantResponse)
async def update_plant(plant_id: int, plant: PlantCreate):
    """Update plant information"""
    if plant_id not in plants_db:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    plant_data = plants_db[plant_id]
    update_data = plant.dict(exclude_unset=True)
    plant_data.update(update_data)
    plant_data["updated_at"] = datetime.now()
    
    return plant_data

@router.delete("/{plant_id}")
async def delete_plant(plant_id: int):
    """Delete a plant from monitoring"""
    if plant_id not in plants_db:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    del plants_db[plant_id]
    if plant_id in sensor_data_db:
        del sensor_data_db[plant_id]
    
    return {"message": "Plant deleted successfully"}

@router.post("/{plant_id}/sensor-data", response_model=SensorDataResponse)
async def add_sensor_data(plant_id: int, sensor_data: SensorDataCreate):
    """Add sensor data for a plant"""
    if plant_id not in plants_db:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    if plant_id not in sensor_data_db:
        sensor_data_db[plant_id] = []
    
    data_entry = {
        "id": len(sensor_data_db[plant_id]) + 1,
        **sensor_data.dict(),
        "timestamp": datetime.now(),
    }
    
    sensor_data_db[plant_id].append(data_entry)
    return data_entry

@router.get("/{plant_id}/sensor-data", response_model=List[SensorDataResponse])
async def get_sensor_data(
    plant_id: int,
    limit: Optional[int] = 100
):
    """Get sensor data for a plant"""
    if plant_id not in plants_db:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    data = sensor_data_db.get(plant_id, [])
    return data[-limit:] if limit else data


@router.post("/mock/generate")
async def generate_mock_data(count: int = 15):
    """Generate random plant data with sensor readings and health analysis
    
    Generates a mix of healthy, dehydrated, and diseased plants.
    Default count is 15 plants (8 healthy, 4 dehydrated, 3 diseased)
    """
    global plant_counter
    
    # Clear existing data
    plants_db.clear()
    sensor_data_db.clear()
    plant_counter = 0
    
    # Generate plants
    mock_plants = MockDataGenerator.generate_random_plants(count)
    
    plants_with_analysis = []
    
    # Distribute plants across health types for variety
    health_types = []
    healthy_count = max(1, count // 2)  # ~50% healthy
    dehydrated_count = max(1, count // 4)  # ~25% dehydrated
    diseased_count = count - healthy_count - dehydrated_count  # ~25% diseased
    
    health_types.extend(["healthy"] * healthy_count)
    health_types.extend(["dehydrated"] * dehydrated_count)
    health_types.extend(["diseased"] * diseased_count)
    
    for idx, plant_data in enumerate(mock_plants):
        plant_counter += 1
        plant_data["id"] = plant_counter
        plants_db[plant_counter] = plant_data
        
        # Get health type for this plant (cycling through distribution)
        health_type = health_types[idx % len(health_types)]
        
        # Generate sensor data for each plant with specific health profile
        sensor_readings = MockDataGenerator.generate_sensor_data(
            plant_counter, 
            days=7,
            health_type=health_type
        )
        sensor_data_db[plant_counter] = sensor_readings
        
        # Analyze plant health
        analysis = MockDataGenerator.analyze_plant_health(sensor_readings)
        
        # Update plant health status based on analysis
        plant_data["current_health_status"] = analysis["health_status"]
        
        plants_with_analysis.append({
            "plant": plant_data,
            "health_analysis": analysis,
            "recent_sensor_data": sensor_readings[-10:] if sensor_readings else []
        })
    
    return {
        "message": f"Generated {count} plants with analysis (mix of healthy, dehydrated, and diseased)",
        "plants": plants_with_analysis
    }


@router.post("/mock/refresh")
async def refresh_mock_data():
    """Refresh sensor data for existing plants"""
    if not plants_db:
        raise HTTPException(status_code=400, detail="No plants exist. Generate mock data first.")
    
    updated_plants = []
    for plant_id, plant_data in plants_db.items():
        # Generate new sensor data
        new_sensor_data = MockDataGenerator.generate_sensor_data(plant_id, days=1)
        
        if plant_id not in sensor_data_db:
            sensor_data_db[plant_id] = []
        
        sensor_data_db[plant_id].extend(new_sensor_data)
        
        # Analyze health
        analysis = MockDataGenerator.analyze_plant_health(sensor_data_db[plant_id][-28:])
        
        # Update plant status
        plant_data["current_health_status"] = analysis["health_status"]
        plant_data["updated_at"] = datetime.now()
        
        updated_plants.append({
            "plant": plant_data,
            "health_analysis": analysis
        })
    
    return {
        "message": "Plant data refreshed",
        "plants": updated_plants
    }


@router.post("/real/generate")
async def generate_real_data(count: int = 12, api_key: Optional[str] = None):
    """Generate plant data using real API data (OpenWeatherMap)
    
    Generates a mix of healthy, dehydrated, and diseased plants.
    Default count is 12 plants with variety in health status.
    """
    global plant_counter
    
    # Clear existing data
    plants_db.clear()
    sensor_data_db.clear()
    plant_counter = 0
    
    # Generate plants with real API data
    result = await RealDataService.generate_real_plants_with_data(api_key, count)
    
    plants_with_analysis = []
    for item in result["plants"]:
        plant_data = item["plant"]
        plant_counter += 1
        plant_data["id"] = plant_counter
        plants_db[plant_counter] = plant_data
        
        # Store sensor data
        sensor_readings = item["sensor_readings"]
        sensor_data_db[plant_counter] = sensor_readings
        
        # Analyze plant health
        analysis = MockDataGenerator.analyze_plant_health(sensor_readings)
        
        # Update plant health status based on analysis
        plant_data["current_health_status"] = analysis["health_status"]
        
        plants_with_analysis.append({
            "plant": plant_data,
            "health_analysis": analysis,
            "recent_sensor_data": sensor_readings[-10:] if sensor_readings else [],
            "data_source": item.get("data_source", "API"),
            "api_location": plant_data.get("api_location", "")
        })
    
    return {
        "message": f"Generated {count} plants with real API data (mix of healthy, dehydrated, and diseased)",
        "plants": plants_with_analysis,
        "note": result.get("note", ""),
        "api_key_info": result.get("api_key_info", "")
    }


@router.post("/real/refresh")
async def refresh_real_data(api_key: Optional[str] = None):
    """Refresh sensor data for existing plants using real API"""
    if not plants_db:
        raise HTTPException(status_code=400, detail="No plants exist. Generate data first.")
    
    updated_plants = []
    for plant_id, plant_data in plants_db.items():
        # Get latitude/longitude if available
        latitude = plant_data.get("latitude")
        longitude = plant_data.get("longitude")
        
        if latitude and longitude:
            # Fetch real API data
            api_result = await RealDataService.refresh_plant_data(
                plant_id, latitude, longitude, api_key
            )
            
            if api_result and "sensor_data" in api_result:
                if plant_id not in sensor_data_db:
                    sensor_data_db[plant_id] = []
                
                sensor_data_db[plant_id].append(api_result["sensor_data"])
        else:
            # Fallback to mock data if no coordinates
            new_sensor_data = MockDataGenerator.generate_sensor_data(plant_id, days=1)
            if plant_id not in sensor_data_db:
                sensor_data_db[plant_id] = []
            sensor_data_db[plant_id].extend(new_sensor_data)
        
        # Analyze health using recent data
        recent_data = sensor_data_db.get(plant_id, [])[-28:] if plant_id in sensor_data_db else []
        analysis = MockDataGenerator.analyze_plant_health(recent_data)
        
        # Update plant status
        plant_data["current_health_status"] = analysis["health_status"]
        plant_data["updated_at"] = datetime.now()
        
        updated_plants.append({
            "plant": plant_data,
            "health_analysis": analysis
        })
    
    return {
        "message": "Plant data refreshed from API",
        "plants": updated_plants
    }


@router.post("/ai/analyze-all")
async def analyze_all_with_ai(provider: str = "gemini", api_key: Optional[str] = None):
    """Analyze all plants with selected AI provider"""
    if not plants_db:
        raise HTTPException(status_code=400, detail="No plants exist")
    
    if not api_key or api_key.strip() == "":
        raise HTTPException(status_code=400, detail="API key is required")
    
    if provider not in ["gemini", "groq"]:
        raise HTTPException(status_code=400, detail="Provider must be 'gemini' or 'groq'")
    
    results = []
    for plant_id, plant_data in plants_db.items():
        sensor_readings = sensor_data_db.get(plant_id, [])
        
        recent_data = sensor_readings[-28:] if len(sensor_readings) > 28 else sensor_readings
        
        # Get AI analysis based on provider
        if provider == "gemini":
            ai_result = await AIAnalysisService.analyze_with_gemini(plant_data, recent_data, api_key)
        else:
            ai_result = await AIAnalysisService.analyze_with_groq(plant_data, recent_data, api_key)
        
        if ai_result:
            parsed = AIAnalysisService.parse_ai_response(ai_result["ai_analysis"])
            results.append({
                "plant_id": plant_id,
                "plant_name": plant_data.get("name", "Unknown"),
                "species": plant_data.get("species", "Unknown"),
                "ai_provider": ai_result["ai_provider"],
                "ai_analysis": ai_result["ai_analysis"],
                "health_status": parsed["health_status"],
                "health_score": parsed["health_score"],
            })
    
    return {
        "message": f"Analyzed {len(results)} plants with {provider}",
        "provider": provider,
        "results": results,
        "info": {
            "gemini": "Get free API key: https://ai.google.dev/",
            "groq": "Get free API key: https://console.groq.com/"
        }
    }


@router.post("/{plant_id}/analyze-with-gemini")
async def analyze_plant_with_gemini(plant_id: int, api_key: str):
    """Analyze plant health using Google Gemini AI"""
    if plant_id not in plants_db:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    if not api_key or api_key.strip() == "":
        raise HTTPException(status_code=400, detail="Gemini API key is required")
    
    plant_data = plants_db[plant_id]
    sensor_readings = sensor_data_db.get(plant_id, [])
    
    if not sensor_readings:
        raise HTTPException(status_code=400, detail="No sensor data available for this plant")
    
    # Use recent 28 days of data
    recent_data = sensor_readings[-28:] if len(sensor_readings) > 28 else sensor_readings
    
    # Get AI analysis
    ai_result = await AIAnalysisService.analyze_with_gemini(plant_data, recent_data, api_key)
    
    if not ai_result:
        raise HTTPException(status_code=500, detail="Failed to get Gemini analysis. Check your API key.")
    
    # Parse response
    parsed = AIAnalysisService.parse_ai_response(ai_result["ai_analysis"])
    
    return {
        "plant_id": plant_id,
        "plant_name": plant_data.get("name", "Unknown"),
        "ai_provider": ai_result["ai_provider"],
        "ai_analysis": ai_result["ai_analysis"],
        "health_status": parsed["health_status"],
        "health_score": parsed["health_score"],
        "timestamp": ai_result["timestamp"]
    }


@router.post("/{plant_id}/analyze-with-groq")
async def analyze_plant_with_groq(plant_id: int, api_key: str):
    """Analyze plant health using Groq AI"""
    if plant_id not in plants_db:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    if not api_key or api_key.strip() == "":
        raise HTTPException(status_code=400, detail="Groq API key is required")
    
    plant_data = plants_db[plant_id]
    sensor_readings = sensor_data_db.get(plant_id, [])
    
    if not sensor_readings:
        raise HTTPException(status_code=400, detail="No sensor data available for this plant")
    
    # Use recent 28 days of data
    recent_data = sensor_readings[-28:] if len(sensor_readings) > 28 else sensor_readings
    
    # Get AI analysis
    ai_result = await AIAnalysisService.analyze_with_groq(plant_data, recent_data, api_key)
    
    if not ai_result:
        raise HTTPException(status_code=500, detail="Failed to get Groq analysis. Check your API key.")
    
    # Parse response
    parsed = AIAnalysisService.parse_ai_response(ai_result["ai_analysis"])
    
    return {
        "plant_id": plant_id,
        "plant_name": plant_data.get("name", "Unknown"),
        "ai_provider": ai_result["ai_provider"],
        "ai_analysis": ai_result["ai_analysis"],
        "health_status": parsed["health_status"],
        "health_score": parsed["health_score"],
        "timestamp": ai_result["timestamp"]
    }

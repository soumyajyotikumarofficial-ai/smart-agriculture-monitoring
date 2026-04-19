#!/usr/bin/env python3
"""
Test script for Smart Agriculture Monitoring System API
"""
import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def test_api():
    print("Testing Smart Agriculture Monitoring System API")
    print("=" * 50)

    # Test root endpoint
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✓ Root endpoint: {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Root endpoint failed: {e}")
        return

    # Create a plant
    plant_data = {
        "plant_id": "test_plant_001",
        "plant_name": "Test Tomato Plant"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/plants/", json=plant_data)
        print(f"✓ Create plant: {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Create plant failed: {e}")
        return

    # Get all plants
    try:
        response = requests.get(f"{BASE_URL}/api/plants/")
        print(f"✓ Get plants: {response.status_code}")
        plants = response.json()
        print(f"  Found {len(plants)} plants")
    except Exception as e:
        print(f"✗ Get plants failed: {e}")

    # Add sensor data (USER input)
    sensor_data = {
        "plant_id": "test_plant_001",
        "temperature": 25.5,
        "humidity": 65.0,
        "soil_moisture": 75.0,
        "input_source": "USER",
        "disease_info": None
    }
    try:
        response = requests.post(f"{BASE_URL}/api/sensor-data/", json=sensor_data)
        print(f"✓ Add sensor data (USER): {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Add sensor data failed: {e}")

    # Simulate RPI data
    try:
        response = requests.post(f"{BASE_URL}/api/sensor-data/simulate-rpi/test_plant_001")
        print(f"✓ Simulate RPI data: {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Simulate RPI data failed: {e}")

    # Get sensor data
    try:
        response = requests.get(f"{BASE_URL}/api/sensor-data/?plant_id=test_plant_001")
        print(f"✓ Get sensor data: {response.status_code}")
        data = response.json()
        print(f"  Found {len(data)} records")
    except Exception as e:
        print(f"✗ Get sensor data failed: {e}")

    # Test batch sensor data
    batch_data = {
        "data": [
            {
                "plant_id": "test_plant_001",
                "temperature": 26.0,
                "humidity": 70.0,
                "soil_moisture": 80.0,
                "input_source": "USER",
                "disease_info": "Minor leaf spot detected"
            },
            {
                "plant_id": "test_plant_001",
                "temperature": 24.5,
                "humidity": 60.0,
                "soil_moisture": 72.0,
                "input_source": "RPI",
                "disease_info": None
            }
        ]
    }
    try:
        response = requests.post(f"{BASE_URL}/api/sensor-data/batch", json=batch_data)
        print(f"✓ Batch sensor data: {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Batch sensor data failed: {e}")

    print("\nAPI Testing Complete!")
    print("Visit http://127.0.0.1:8000/docs for interactive API documentation")

if __name__ == "__main__":
    test_api()
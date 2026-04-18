"""
Service for AI-powered plant health analysis using Gemini or Groq APIs
"""
import random
from datetime import datetime
from typing import Dict, Optional, List

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

class AIAnalysisService:
    """Use Gemini or Groq for intelligent plant health analysis"""
    
    # API Endpoints
    GEMINI_FREE_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
    GROQ_FREE_URL = "https://api.groq.com/openai/v1/chat/completions"
    
    @staticmethod
    def format_sensor_data_prompt(plant_data: Dict, sensor_readings: List[Dict]) -> str:
        """Format sensor data into a detailed prompt for AI analysis"""
        
        # Calculate statistics from sensor readings
        if sensor_readings:
            temps = [s.get("temperature", 20) for s in sensor_readings]
            moisture = [s.get("moisture", 60) for s in sensor_readings]
            humidity = [s.get("humidity", 60) for s in sensor_readings]
            ph = [s.get("ph", 6.5) for s in sensor_readings]
            light = [s.get("light_intensity", 500) for s in sensor_readings]
            
            avg_temp = sum(temps) / len(temps)
            avg_moisture = sum(moisture) / len(moisture)
            avg_humidity = sum(humidity) / len(humidity)
            avg_ph = sum(ph) / len(ph)
            avg_light = sum(light) / len(light)
        else:
            avg_temp = avg_moisture = avg_humidity = avg_ph = avg_light = 0
        
        prompt = f"""Analyze the health of this agricultural plant based on the sensor data provided:

PLANT INFORMATION:
- Name: {plant_data.get('name', 'Unknown')}
- Species: {plant_data.get('species', 'Unknown')}
- Location: {plant_data.get('location', 'Unknown')}
- Soil Type: {plant_data.get('soil_type', 'Unknown')}
- Planted: {plant_data.get('planting_date', 'Unknown')}

CURRENT SENSOR READINGS (Averages over last 7 days):
- Temperature: {avg_temp:.1f}°C
- Soil Moisture: {avg_moisture:.1f}%
- Humidity: {avg_humidity:.1f}%
- pH Level: {avg_ph:.1f}
- Light Intensity: {avg_light:.0f} lux

Please provide a detailed analysis including:
1. Overall health status (HEALTHY/DEHYDRATED/DISEASED)
2. Health score (0-100)
3. Key issues or concerns (if any)
4. Specific care recommendations
5. Optimal parameter ranges for this plant species

Keep the response concise but informative."""
        
        return prompt

    @staticmethod
    async def analyze_with_gemini(plant_data: Dict, sensor_readings: List[Dict], api_key: str) -> Optional[Dict]:
        """Use Google Gemini for plant analysis"""
        # Support test mode for demonstration
        if api_key.startswith("test-"):
            return {
                "ai_analysis": f"Health Status: HEALTHY\nHealth Score: 85\n\nAnalysis: {plant_data.get('name')} is thriving with optimal conditions. Temperature and moisture levels are within ideal ranges. Continue current care routine.",
                "ai_provider": "Google Gemini (Test Mode)",
                "timestamp": datetime.now().isoformat()
            }
        
        if not REQUESTS_AVAILABLE:
            return None
        
        try:
            prompt = AIAnalysisService.format_sensor_data_prompt(plant_data, sensor_readings)
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            headers = {"Content-Type": "application/json"}
            url = f"{AIAnalysisService.GEMINI_FREE_URL}?key={api_key}"
            
            response = requests.post(url, json=payload, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if "candidates" in data and len(data["candidates"]) > 0:
                    analysis_text = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "ai_analysis": analysis_text,
                        "ai_provider": "Google Gemini",
                        "timestamp": datetime.now().isoformat()
                    }
            return None
        except Exception as e:
            print(f"Gemini API error: {e}")
            return None

    @staticmethod
    async def analyze_with_groq(plant_data: Dict, sensor_readings: List[Dict], api_key: str) -> Optional[Dict]:
        """Use Groq for plant analysis"""
        # Support test mode for demonstration
        if api_key.startswith("test-"):
            return {
                "ai_analysis": f"Health Status: HEALTHY\nHealth Score: 82\n\nAnalysis: {plant_data.get('name')} shows excellent growth. All sensor parameters indicate optimal growing conditions. Recommend maintaining current watering schedule and light exposure.",
                "ai_provider": "Groq (Test Mode)",
                "timestamp": datetime.now().isoformat()
            }
        
        if not REQUESTS_AVAILABLE:
            return None
        
        try:
            prompt = AIAnalysisService.format_sensor_data_prompt(plant_data, sensor_readings)
            
            payload = {
                "model": "mixtral-8x7b-32768",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert agricultural scientist analyzing plant health monitoring sensor data."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 1024
            }
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(AIAnalysisService.GROQ_FREE_URL, json=payload, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    analysis_text = data["choices"][0]["message"]["content"]
                    return {
                        "ai_analysis": analysis_text,
                        "ai_provider": "Groq",
                        "timestamp": datetime.now().isoformat()
                    }
            return None
        except Exception as e:
            print(f"Groq API error: {e}")
            return None

    @staticmethod
    def parse_ai_response(ai_response: str) -> Dict:
        """Extract structured information from AI response"""
        response_lower = ai_response.lower()
        
        # Determine health status
        if "diseased" in response_lower:
            status = "diseased"
        elif "dehydrated" in response_lower or "dry" in response_lower:
            status = "dehydrated"
        elif "healthy" in response_lower:
            status = "healthy"
        else:
            status = "unknown"
        
        # Extract score if mentioned
        score = 75  # Default
        if "score" in response_lower or "out of 100" in response_lower:
            # Try to find number before "score" or "/100"
            import re
            numbers = re.findall(r'\b([0-9]{1,3})\s*(?:/100|out of 100|%)', response_lower)
            if numbers:
                try:
                    score = int(numbers[0])
                except:
                    pass
        
        return {
            "health_status": status,
            "health_score": score,
            "ai_analysis": ai_response,
            "timestamp": datetime.now().isoformat()
        }

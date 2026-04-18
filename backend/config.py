import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv is optional, app can run without it
    pass

class Settings:
    """Application settings and configuration"""
    
    # API
    APP_NAME = "Smart Agriculture Monitoring System"
    APP_VERSION = "1.0.0"
    API_PREFIX = "/api"
    DEBUG = os.getenv("DEBUG", "False") == "True"
    
    # Server
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL", 
        "sqlite:///./agriculture.sqlite"
    )
    
    # ML Models
    DISEASE_MODEL_PATH = os.getenv(
        "DISEASE_MODEL_PATH",
        "./models/disease_detection.h5"
    )
    
    # Sensor thresholds
    MOISTURE_OPTIMAL_MIN = 60.0
    MOISTURE_OPTIMAL_MAX = 80.0
    MOISTURE_DEHYDRATED = 40.0
    
    TEMPERATURE_OPTIMAL_MIN = 20.0
    TEMPERATURE_OPTIMAL_MAX = 30.0
    
    PH_OPTIMAL_MIN = 6.0
    PH_OPTIMAL_MAX = 7.5
    
    LIGHT_OPTIMAL_MIN = 1000  # lux
    LIGHT_OPTIMAL_MAX = 3000  # lux
    
    # Alert thresholds
    ALERT_DISEASE_CONFIDENCE = 0.7
    CRITICAL_ALERT_MOISTURE = 35.0
    CRITICAL_ALERT_TEMPERATURE = 35.0
    
    # CORS
    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:8501",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8501",
    ]
    
    # JWT
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

settings = Settings()

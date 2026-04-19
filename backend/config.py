import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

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
    
    # Databricks configuration
    DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
    DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")
    USE_DATABRICKS = os.getenv("USE_DATABRICKS", "False").lower() == "true"
    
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
    
    # CORS
    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:8501",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8501",
    ]

# Create settings instance
settings = Settings()

# Database setup
if settings.USE_DATABRICKS:
    # Use Databricks/Lakebase database
    from sqlalchemy import create_engine
    from sqlalchemy.pool import StaticPool
    
    # For Databricks, we'll use the connection string provided
    engine = create_engine(
        settings.DATABASE_URL,
        poolclass=StaticPool,
        connect_args={
            "sslmode": "require",
        }
    )
else:
    # Use SQLite for development
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

settings = Settings()

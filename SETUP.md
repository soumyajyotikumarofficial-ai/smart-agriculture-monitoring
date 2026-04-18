# Smart Agriculture Monitoring System Setup Guide

## Overview

This guide walks through setting up and running the Smart Agriculture Monitoring System with all components.

## System Requirements

- Python 3.9+
- Node.js 16+ (for React frontend)
- Git
- 4GB RAM minimum
- Windows/macOS/Linux

## Installation & Setup

### 1. Backend Setup (FastAPI)

#### Step 1: Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Step 2: Create Environment File
Create `.env` file in `backend/` directory:
```env
DEBUG=True
HOST=0.0.0.0
PORT=8000
DATABASE_URL=sqlite:///agriculture.sqlite
SECRET_KEY=your-secret-key-here
```

#### Step 3: Run Backend Server
```bash
# From backend directory
python -m app.main
```

Backend will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs` (Swagger UI)

### 2. React Frontend Setup

#### Step 1: Install Dependencies
```bash
cd frontend-react
npm install
```

#### Step 2: Create Environment File
Create `.env` file in `frontend-react/`:
```env
REACT_APP_API_URL=http://localhost:8000
```

#### Step 3: Run Development Server
```bash
npm start
```

Dashboard will be available at: `http://localhost:3000`

### 3. Streamlit Frontend Setup

#### Step 1: Install Dependencies
```bash
cd frontend-streamlit
pip install -r requirements.txt
```

#### Step 2: Run Streamlit App
```bash
streamlit run app.py
```

Monitoring app will be available at: `http://localhost:8501`

## Project Structure

```
Smart_Agriculture_Monitoring/
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── models/            # Data schemas
│   │   │   ├── __init__.py
│   │   │   └── schemas.py
│   │   ├── services/          # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── disease_detection.py
│   │   │   ├── sensor_analysis.py
│   │   │   └── alert_service.py
│   │   ├── routes/            # API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── plants.py
│   │   │   ├── analysis.py
│   │   │   └── alerts.py
│   │   ├── __init__.py
│   │   └── main.py            # FastAPI app
│   ├── config.py              # Configuration
│   ├── requirements.txt
│   └── .env
│
├── frontend-react/             # React Dashboard
│   ├── src/
│   │   ├── components/        # Reusable components
│   │   │   ├── Header.js
│   │   │   ├── Header.css
│   │   │   ├── PlantsList.js
│   │   │   ├── PlantsList.css
│   │   │   ├── PlantCard.js
│   │   │   └── PlantCard.css
│   │   ├── pages/             # Page components
│   │   │   ├── Dashboard.js
│   │   │   └── Dashboard.css
│   │   ├── App.js
│   │   ├── App.css
│   │   ├── index.js
│   │   └── index.css
│   ├── public/
│   │   └── index.html
│   ├── package.json
│   └── .env
│
├── frontend-streamlit/         # Streamlit App
│   ├── app.py                 # Main app
│   └── requirements.txt
│
└── README.md
```

## API Endpoints

### Plants
- `GET /api/plants` - Get all plants
- `POST /api/plants` - Register new plant
- `GET /api/plants/{plant_id}` - Get plant details
- `PUT /api/plants/{plant_id}` - Update plant
- `DELETE /api/plants/{plant_id}` - Delete plant
- `POST /api/plants/{plant_id}/sensor-data` - Add sensor data
- `GET /api/plants/{plant_id}/sensor-data` - Get sensor data

### Analysis
- `POST /api/analyze/image` - Analyze plant image
- `POST /api/analyze/sensors` - Analyze sensor data
- `POST /api/analyze/combined` - Combined analysis

### Alerts
- `GET /api/alerts` - Get all alerts
- `POST /api/alerts/{plant_id}/generate` - Generate alerts
- `GET /api/alerts/{alert_id}` - Get alert details
- `PATCH /api/alerts/{alert_id}/resolve` - Resolve alert
- `DELETE /api/alerts/{alert_id}` - Delete alert
- `GET /api/alerts/summary/stats` - Alert statistics

## Features

### Plant Health Detection
- **Healthy**: Optimal conditions (moisture 60-80%, temp 20-30°C)
- **Dehydrated**: Low moisture (<40%), high temperature
- **Diseased**: Disease detected by ML model

### Disease Detection
- Powdery Mildew
- Leaf Blight
- Rust
- Mosaic Virus
- Early Blight
- Late Blight

### Alert System
- **CRITICAL**: Disease with severe dehydration
- **HIGH**: Extreme conditions with disease
- **MEDIUM**: Single disease or significant sensor anomaly
- **LOW**: Minor sensor deviations

### Sensor Analysis
- Soil Moisture
- Temperature
- Humidity
- pH Level
- Light Intensity
- NPK Nutrients (optional)

## Usage Examples

### 1. Register a Plant
```bash
curl -X POST http://localhost:8000/api/plants \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Tomato Plant",
    "species": "Solanum lycopersicum",
    "location": "Greenhouse A",
    "soil_type": "Loamy"
  }'
```

### 2. Add Sensor Data
```bash
curl -X POST http://localhost:8000/api/plants/1/sensor-data \
  -H "Content-Type: application/json" \
  -d '{
    "plant_id": 1,
    "moisture": 65,
    "temperature": 25,
    "humidity": 55,
    "ph": 6.5,
    "light_intensity": 1500
  }'
```

### 3. Analyze Sensors
```bash
curl -X POST http://localhost:8000/api/analyze/sensors \
  -H "Content-Type: application/json" \
  -d '{
    "plant_id": 1,
    "moisture": 65,
    "temperature": 25,
    "humidity": 55,
    "ph": 6.5,
    "light_intensity": 1500
  }'
```

## Troubleshooting

### Backend Issues
1. **Port already in use**: Change PORT in .env
2. **Import errors**: Reinstall requirements: `pip install -r requirements.txt --force-reinstall`
3. **Database errors**: Delete `agriculture.sqlite` and restart

### React Issues
1. **Dependencies not installing**: `npm cache clean --force && npm install`
2. **Port 3000 in use**: `npm start -- --port 3001`
3. **CORS errors**: Ensure backend is running and CORS_ORIGINS in config.py includes React URL

### Streamlit Issues
1. **Module not found**: `pip install -r frontend-streamlit/requirements.txt`
2. **Connection refused**: Check backend is running on port 8000
3. **Cache issues**: Clear cache with `streamlit cache clear`

## Performance Optimization

1. **Database**: Use PostgreSQL in production instead of SQLite
2. **Caching**: Implement Redis for caching frequent queries
3. **ML Models**: Use TensorFlow Lite for faster inference
4. **Frontend**: Use React code splitting for faster loading

## Security Considerations

1. Change `SECRET_KEY` in production
2. Use HTTPS in production
3. Implement authentication with JWT tokens
4. Validate all user inputs
5. Use environment variables for sensitive data
6. Enable CORS only for trusted origins

## Next Steps

1. **Connect real sensors** using IoT devices (Arduino, Raspberry Pi)
2. **Integrate real ML models** (PlantVillage datasets)
3. **Add database migrations** using Alembic
4. **Implement user authentication**
5. **Add email/SMS notifications**
6. **Deploy to cloud** (AWS, Heroku, etc.)
7. **Add mobile app** using React Native

## Support & Documentation

- API Docs: `http://localhost:8000/docs`
- Streamlit Docs: https://docs.streamlit.io
- React Docs: https://react.dev
- FastAPI Docs: https://fastapi.tiangolo.com

## License

MIT License - See LICENSE file for details

---

**Version**: 1.0.0  
**Last Updated**: April 2026

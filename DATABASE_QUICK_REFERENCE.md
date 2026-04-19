# Quick Reference: Database Tables and SQL Queries

## 📋 Database Summary

| Table | Purpose | Type | Records | Query |
|-------|---------|------|---------|-------|
| `plants` | Plant registry | INPUT | All registered plants | `SELECT * FROM plants;` |
| `sensor_data` | Sensor readings | INPUT (Optional) | Temperature, Humidity, Moisture | `SELECT * FROM sensor_data;` |
| `plant_analysis_results` | AI Analysis & Remedies | OUTPUT | Analysis & Recommendations | `SELECT * FROM plant_analysis_results;` |
| `alerts` | Plant health alerts | SYSTEM | Health issues detected | `SELECT * FROM alerts;` |

---

## 🚀 Quick Start SQL Commands

### **1. Check Your Added Plant**
```sql
-- View all plants
SELECT plant_id, plant_name, created_on FROM plants;

-- View specific plant
SELECT * FROM plants WHERE plant_id = 'plant_001';

-- Count total plants
SELECT COUNT(*) as total_plants FROM plants;
```

### **2. View Sensor Data (If Added)**
```sql
-- All sensor readings
SELECT plant_id, temperature, humidity, soil_moisture, input_source, created_on 
FROM sensor_data 
ORDER BY created_on DESC;

-- Latest reading per plant
SELECT DISTINCT ON (plant_id) * 
FROM sensor_data 
ORDER BY plant_id, created_on DESC;

-- Sensor stats for a plant
SELECT 
    plant_id,
    COUNT(*) as reading_count,
    AVG(temperature) as avg_temp,
    AVG(humidity) as avg_humidity,
    AVG(soil_moisture) as avg_moisture
FROM sensor_data 
WHERE plant_id = 'plant_001'
GROUP BY plant_id;
```

### **3. View AI Analysis Results** ⭐ **OUTPUT TABLE**
```sql
-- All analysis results
SELECT * FROM plant_analysis_results ORDER BY analysis_timestamp DESC;

-- Latest analysis for a plant
SELECT * FROM plant_analysis_results 
WHERE plant_id = 'plant_001' 
ORDER BY analysis_timestamp DESC 
LIMIT 1;

-- Healthy plants
SELECT plant_id, plant_name, health_score, health_status, ai_provider 
FROM plants p
LEFT JOIN plant_analysis_results par ON p.plant_id = par.plant_id
WHERE par.health_status = 'healthy'
ORDER BY par.analysis_timestamp DESC;

-- Diseased plants with recommendations
SELECT 
    plant_id,
    health_status,
    detected_disease,
    pest_control_recommendation,
    analysis_timestamp
FROM plant_analysis_results 
WHERE health_status = 'diseased'
ORDER BY analysis_timestamp DESC;

-- Dehydrated plants with watering advice
SELECT 
    par.plant_id,
    par.soil_moisture,
    par.watering_recommendation,
    par.analysis_timestamp
FROM plant_analysis_results par
WHERE par.health_status = 'dehydrated'
ORDER BY par.soil_moisture ASC;
```

### **4. View Analysis Recommendations**
```sql
-- Get all care recommendations
SELECT 
    plant_id,
    health_status,
    watering_recommendation,
    fertilization_recommendation,
    pest_control_recommendation,
    general_care_tips
FROM plant_analysis_results 
WHERE plant_id = 'plant_001'
ORDER BY analysis_timestamp DESC
LIMIT 1;
```

### **5. Analytics Dashboard Queries**

**Health Status Summary:**
```sql
SELECT 
    health_status,
    COUNT(*) as count,
    ROUND(AVG(health_score), 2) as avg_health_score
FROM plant_analysis_results
GROUP BY health_status;
```

**Plant Comparison:**
```sql
SELECT 
    p.plant_id,
    p.plant_name,
    par.health_status,
    par.health_score,
    par.detected_disease,
    par.ai_provider,
    par.analysis_timestamp
FROM plants p
LEFT JOIN plant_analysis_results par ON p.plant_id = par.plant_id
ORDER BY p.created_on DESC;
```

**AI Performance:**
```sql
SELECT 
    ai_provider,
    COUNT(*) as analyses_count,
    ROUND(AVG(health_score), 2) as avg_health_score,
    ROUND(AVG(processing_time_ms), 0) as avg_time_ms
FROM plant_analysis_results
GROUP BY ai_provider;
```

---

## 📡 API Endpoints to Check Data

### **View Databricks Table Data via API:**

```bash
# Get all plants
curl http://127.0.0.1:8000/api/plants

# Get specific plant
curl http://127.0.0.1:8000/api/plants/{plant_id}

# Get sensor data
curl http://127.0.0.1:8000/api/sensor-data

# Get all analysis results
curl http://127.0.0.1:8000/api/analysis-results

# Get analysis for specific plant
curl http://127.0.0.1:8000/api/analysis-results/{plant_id}

# Get latest analysis
curl http://127.0.0.1:8000/api/analysis-results/{plant_id}/latest

# Get health status summary
curl http://127.0.0.1:8000/api/analysis-results/healthstatus/summary

# Get AI provider stats
curl http://127.0.0.1:8000/api/analysis-results/ai-provider/stats
```

---

## 🔄 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                  USER INTERFACE (React Dashboard)              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    POST /api/plants
                    ├── plant_id: "tomato_01"
                    └── plant_name: "Heirloom Tomato"
                             │
                             ▼
                    ┌─────────────────┐
                    │  plants TABLE   │  ◄── INPUT
                    │  (SQLite/DB)    │
                    └────────┬────────┘
                             │
                    (Optional Sensor Data)
                             │
                    POST /api/sensor-data
                    ├── temperature: 25.5°C
                    ├── humidity: 65%
                    └── soil_moisture: 75%
                             │
                             ▼
                    ┌──────────────────────┐
                    │ sensor_data TABLE    │  ◄── INPUT (OPTIONAL)
                    │ (Keep readings log)  │
                    └──────┬───────────────┘
                             │
                    (AI Analysis Process)
                             │
                    POST /api/ai/analyze (Gemini/Groq)
                    ├── Analyzes plant health
                    ├── Detects diseases
                    └── Generates recommendations
                             │
                             ▼
                    ┌──────────────────────────────────┐
                    │ plant_analysis_results TABLE     │  ◄── OUTPUT
                    │                                  │
                    │ ✓ Health Status                  │
                    │ ✓ Health Score                   │
                    │ ✓ Disease Detection              │
                    │ ✓ Watering Recommendations       │
                    │ ✓ Fertilization Recommendations │
                    │ ✓ Pest Control Tips              │
                    │ ✓ AI Provider Info               │
                    └──────┬───────────────────────────┘
                             │
                             ▼
            ┌────────────────────────────────────────┐
            │  Dashboard Display                     │
            │  ✓ Health Badges (Healthy/Diseased)   │
            │  ✓ Recommendations Cards               │
            │  ✓ Analysis Results                    │
            │  ✓ Care Tips                           │
            └────────────────────────────────────────┘
```

---

## 🛠️ Verification Steps

### **Step 1: Add a Plant**
```bash
curl -X POST http://127.0.0.1:8000/api/plants \
  -H "Content-Type: application/json" \
  -d '{"plant_id": "test_plant_1", "plant_name": "Test Plant"}'
```

### **Step 2: Verify in Database**
```sql
SELECT * FROM plants WHERE plant_id = 'test_plant_1';
```

### **Step 3: Add Sensor Reading (Optional)**
```bash
curl -X POST http://127.0.0.1:8000/api/sensor-data \
  -H "Content-Type: application/json" \
  -d '{
    "plant_id": "test_plant_1",
    "temperature": 25.5,
    "humidity": 65,
    "soil_moisture": 75,
    "input_source": "USER",
    "disease_info": null
  }'
```

### **Step 4: Verify Sensor Data**
```sql
SELECT * FROM sensor_data WHERE plant_id = 'test_plant_1';
```

### **Step 5: Run AI Analysis**
```bash
curl -X POST http://127.0.0.1:8000/api/ai/analyze \
  -H "Content-Type: application/json" \
  -d '{"plant_id": "test_plant_1", "provider": "gemini"}'
```

### **Step 6: Check Analysis Results** ⭐
```sql
SELECT * FROM plant_analysis_results 
WHERE plant_id = 'test_plant_1'
ORDER BY analysis_timestamp DESC
LIMIT 1;
```

---

## 💾 Database Connection Details

### **For Development (SQLite)**
```
Location: backend/agriculture.sqlite
Connection: Local file
Access: File browser or SQLite CLI
```

### **For Production (Databricks)**
```
Host: <your-databricks-workspace>.cloud.databricks.com
Port: 5432 (PostgreSQL compatible)
Database: agriculture_db
Tables: plants, sensor_data, plant_analysis_results, alerts
```

---

## 🔐 Environment Variables Required

For Databricks connection, set in `.env`:
```env
USE_DATABRICKS=true
DATABRICKS_HOST=your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your-personal-access-token
DATABASE_URL=postgresql://user:password@host:5432/db_name
```

---

## 📚 Additional Resources

- **Databricks SQL Editor**: Access from workspace home
- **API Documentation**: http://127.0.0.1:8000/docs (Swagger UI)
- **Schema Details**: See [DATABRICKS_GUIDE.md](./DATABRICKS_GUIDE.md)

# Databricks Integration Guide

## 📊 Database Architecture

Your Smart Agriculture Monitoring system uses **4 main tables** in Databricks:

### **1. INPUT TABLE: `plants`**
Stores registered plants and their basic information.

```sql
CREATE TABLE IF NOT EXISTS plants (
    id INTEGER PRIMARY KEY,
    plant_id VARCHAR(50) UNIQUE NOT NULL,
    plant_name VARCHAR(100),
    created_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_on TIMESTAMP
);
```

**Example Data:**
```
| id | plant_id  | plant_name | created_on              | updated_on |
|----|-----------|-----------|-------------------------|-----------|
| 1  | plant_001 | Tomato    | 2026-04-19 10:30:00    | NULL      |
| 2  | plant_002 | Lettuce   | 2026-04-19 10:35:00    | NULL      |
```

---

### **2. INPUT TABLE: `sensor_data`**
Stores sensor readings from users or Raspberry Pi devices (OPTIONAL).

```sql
CREATE TABLE IF NOT EXISTS sensor_data (
    id INTEGER PRIMARY KEY,
    plant_id VARCHAR(50) NOT NULL,
    temperature FLOAT,
    humidity FLOAT,
    soil_moisture FLOAT,
    input_source VARCHAR(10),  -- 'USER' or 'RPI'
    disease_info TEXT,
    created_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_on TIMESTAMP,
    FOREIGN KEY (plant_id) REFERENCES plants(plant_id)
);
```

**Example Data:**
```
| id | plant_id  | temperature | humidity | soil_moisture | input_source | disease_info    | created_on         |
|----|-----------|-------------|----------|---------------|--------------|-----------------|--------------------|
| 1  | plant_001 | 25.5        | 65       | 75            | USER         | NULL            | 2026-04-19 10:45:00|
| 2  | plant_001 | 26.0        | 64       | 73            | RPI          | Powdery Mildew  | 2026-04-19 11:00:00|
```

---

### **3. OUTPUT TABLE: `plant_analysis_results`** ⭐
Stores AI analysis results and remedies (AUTO-GENERATED).

```sql
CREATE TABLE IF NOT EXISTS plant_analysis_results (
    id INTEGER PRIMARY KEY,
    plant_id VARCHAR(50) NOT NULL,
    
    -- Sensor data snapshot
    temperature FLOAT,
    humidity FLOAT,
    soil_moisture FLOAT,
    input_source VARCHAR(20),
    
    -- Health Analysis
    health_status VARCHAR(20),       -- 'healthy', 'dehydrated', 'diseased'
    health_score FLOAT,              -- 0-100
    confidence_score FLOAT,          -- 0-1
    detected_disease TEXT,
    
    -- AI Recommendations
    watering_recommendation TEXT,
    fertilization_recommendation TEXT,
    pest_control_recommendation TEXT,
    general_care_tips TEXT,
    
    -- AI Provider Info
    ai_provider VARCHAR(50),         -- 'GEMINI', 'GROQ', etc.
    ai_model VARCHAR(100),
    processing_time_ms INTEGER,
    
    -- Timestamps
    analysis_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    
    FOREIGN KEY (plant_id) REFERENCES plants(plant_id)
);
```

**Example Data:**
```
| id | plant_id  | temperature | humidity | soil_moisture | health_status | health_score | detected_disease |
|----|-----------|-------------|----------|---------------|---------------|--------------|------------------|
| 1  | plant_001 | 25.5        | 65       | 75            | healthy       | 85.5         | NULL             |
| 2  | plant_001 | 26.0        | 64       | 73            | diseased      | 45.0         | Powdery Mildew   |
```

---

### **4. ALERT TABLE: `alerts`**
Stores critical alerts triggered by health issues.

```sql
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY,
    plant_id VARCHAR(50) NOT NULL,
    title VARCHAR(200),
    description TEXT,
    severity VARCHAR(20),      -- 'low', 'medium', 'high', 'critical'
    alert_type VARCHAR(50),    -- 'disease', 'sensor', 'combined'
    is_resolved INTEGER,       -- 0 = unresolved, 1 = resolved
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP,
    FOREIGN KEY (plant_id) REFERENCES plants(plant_id)
);
```

---

## 🔍 How to Check Data in Databricks

### **Method 1: Using Databricks SQL Editor**

1. **Log in to Databricks** → Open SQL Editor
2. **Select your database/catalog**:
   ```sql
   USE agriculture_db;
   ```

3. **View all plants**:
   ```sql
   SELECT * FROM plants;
   ```

4. **View sensor data for a specific plant**:
   ```sql
   SELECT * FROM sensor_data 
   WHERE plant_id = 'plant_001' 
   ORDER BY created_on DESC;
   ```

5. **View analysis results**:
   ```sql
   SELECT * FROM plant_analysis_results 
   WHERE plant_id = 'plant_001' 
   ORDER BY analysis_timestamp DESC;
   ```

6. **View latest analysis for all plants**:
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
   WHERE par.analysis_timestamp = (
       SELECT MAX(analysis_timestamp) 
       FROM plant_analysis_results 
       WHERE plant_id = p.plant_id
   )
   ORDER BY p.created_on DESC;
   ```

---

### **Method 2: Using Python with Databricks SDK**

```python
from databricks import sql

# Connect to Databricks
conn = sql.connect(
    host="your-databricks-host.cloud.databricks.com",
    http_path="/sql/1.0/warehouses/your-warehouse-id",
    auth_type="pat",
    token="your-pat-token"
)

# Query plants
cursor = conn.cursor()
cursor.execute("SELECT * FROM agriculture_db.plants")
plants = cursor.fetchall()

for plant in plants:
    print(f"Plant ID: {plant[1]}, Name: {plant[2]}")

cursor.close()
conn.close()
```

---

### **Method 3: Using Databricks CLI**

```bash
# List all tables
databricks tables list --catalog=main --schema=agriculture_db

# Query data
databricks sql --query "SELECT * FROM agriculture_db.plants LIMIT 10"
```

---

## 📱 API Endpoints for Data Management

### **Plant Management**
```
GET    /api/plants                    → Get all plants
POST   /api/plants                    → Create new plant
GET    /api/plants/{plant_id}         → Get specific plant
PUT    /api/plants/{plant_id}         → Update plant
DELETE /api/plants/{plant_id}         → Delete plant
```

### **Sensor Data (Optional)**
```
GET    /api/sensor-data               → Get all sensor readings
POST   /api/sensor-data               → Submit sensor reading
POST   /api/sensor-data/batch         → Batch submit multiple readings
GET    /api/sensor-data/{plant_id}    → Get readings for plant
```

### **Analysis Results**
```
GET    /api/analysis-results          → Get all analysis results
GET    /api/analysis-results/{plant_id} → Get analyses for plant
POST   /api/ai/analyze                → Run AI analysis on plant data
```

---

## 🛠️ Configuration for Databricks

### **.env File Setup**
```env
# For SQLite (Development)
DATABASE_URL=sqlite:///./agriculture.sqlite

# For Databricks (Production)
USE_DATABRICKS=true
DATABRICKS_HOST=your-workspace-url.cloud.databricks.com
DATABRICKS_TOKEN=your-personal-access-token
DATABASE_URL=postgresql://user:password@your-databricks-host:5432/agriculture_db

# AI Providers (Optional)
GEMINI_API_KEY=your-gemini-api-key
GROQ_API_KEY=your-groq-api-key
```

---

## 📈 Sample Data Flow

### **Scenario: Add Plant → Submit Data → Get Analysis**

**Step 1: Add Plant**
```bash
curl -X POST http://127.0.0.1:8000/api/plants \
  -H "Content-Type: application/json" \
  -d '{"plant_id": "tomato_01", "plant_name": "Heirloom Tomato"}'
```

**Step 2: Submit Sensor Data (Optional)**
```bash
curl -X POST http://127.0.0.1:8000/api/sensor-data \
  -H "Content-Type: application/json" \
  -d '{
    "plant_id": "tomato_01",
    "temperature": 25.5,
    "humidity": 65,
    "soil_moisture": 75,
    "input_source": "USER",
    "disease_info": null
  }'
```

**Step 3: Get AI Analysis**
```bash
curl -X POST http://127.0.0.1:8000/api/ai/analyze \
  -H "Content-Type: application/json" \
  -d '{"plant_id": "tomato_01", "provider": "gemini"}'
```

**Step 4: Check Analysis in Databricks**
```sql
SELECT * FROM plant_analysis_results 
WHERE plant_id = 'tomato_01' 
ORDER BY analysis_timestamp DESC 
LIMIT 1;
```

---

## 📊 Useful Databricks SQL Queries

### **Get Plant Health Summary**
```sql
SELECT 
    p.plant_id,
    p.plant_name,
    COUNT(sd.id) as sensor_readings,
    AVG(sd.temperature) as avg_temperature,
    AVG(sd.humidity) as avg_humidity,
    AVG(sd.soil_moisture) as avg_moisture,
    MAX(par.health_score) as latest_health_score,
    MAX(par.analysis_timestamp) as last_analysis
FROM plants p
LEFT JOIN sensor_data sd ON p.plant_id = sd.plant_id
LEFT JOIN plant_analysis_results par ON p.plant_id = par.plant_id
GROUP BY p.plant_id, p.plant_name
ORDER BY p.created_on DESC;
```

### **Get Diseased Plants**
```sql
SELECT DISTINCT
    p.plant_id,
    p.plant_name,
    par.detected_disease,
    par.pest_control_recommendation,
    par.analysis_timestamp
FROM plants p
INNER JOIN plant_analysis_results par ON p.plant_id = par.plant_id
WHERE par.health_status = 'diseased'
AND par.analysis_timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 7 DAY)
ORDER BY par.analysis_timestamp DESC;
```

### **Get Dehydrated Plants**
```sql
SELECT DISTINCT
    p.plant_id,
    p.plant_name,
    par.soil_moisture,
    par.watering_recommendation,
    par.analysis_timestamp
FROM plants p
INNER JOIN plant_analysis_results par ON p.plant_id = par.plant_id
WHERE par.health_status = 'dehydrated'
ORDER BY par.soil_moisture ASC;
```

### **Analysis Performance Report**
```sql
SELECT 
    ai_provider,
    COUNT(*) as analyses_run,
    AVG(processing_time_ms) as avg_processing_time_ms,
    AVG(health_score) as avg_health_score,
    MIN(analysis_timestamp) as first_analysis,
    MAX(analysis_timestamp) as latest_analysis
FROM plant_analysis_results
WHERE analysis_timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
GROUP BY ai_provider;
```

---

## ✅ Verification Checklist

- [ ] Plant created in `plants` table
- [ ] Sensor data submitted to `sensor_data` table (optional)
- [ ] AI analysis result in `plant_analysis_results` table
- [ ] Health status is correct (healthy/dehydrated/diseased)
- [ ] Recommendations are populated
- [ ] Databricks tables are accessible
- [ ] Data updates in real-time on dashboard

---

## 🚀 Next Steps

1. Set up Databricks connection in `.env`
2. Migrate data from SQLite to Databricks
3. Configure AI providers (Gemini/Groq)
4. Run analysis periodically
5. Set up alerts for critical issues

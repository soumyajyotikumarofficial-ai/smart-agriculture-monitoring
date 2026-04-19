# 📊 Database Checklist & Verification Guide

## Step-by-Step Verification After Adding a Plant

### **✅ Step 1: Verify Plant Created**

**In Database (Databricks/SQLite):**
```sql
-- Check if your plant was added
SELECT * FROM plants WHERE plant_id = 'YOUR_PLANT_ID';

-- Should show:
-- id | plant_id | plant_name | created_on | updated_on
-- 1  | YOUR_ID  | Your Name  | timestamp  | NULL
```

**Via API:**
```bash
curl http://127.0.0.1:8000/api/plants
```

**Expected Response:**
```json
[
  {
    "plant_id": "plant_001",
    "plant_name": "Tomato",
    "created_on": "2026-04-19T10:30:00",
    "updated_on": null
  }
]
```

---

### **✅ Step 2: (Optional) Add Sensor Data**

**API Request:**
```bash
curl -X POST http://127.0.0.1:8000/api/sensor-data \
  -H "Content-Type: application/json" \
  -d '{
    "plant_id": "plant_001",
    "temperature": 25.5,
    "humidity": 65,
    "soil_moisture": 75,
    "input_source": "USER",
    "disease_info": null
  }'
```

**Verify in Database:**
```sql
SELECT * FROM sensor_data WHERE plant_id = 'plant_001';

-- Should show your sensor readings
```

---

### **✅ Step 3: Get AI Analysis Results**

**Run Analysis via API:**
```bash
curl -X POST http://127.0.0.1:8000/api/ai/analyze \
  -H "Content-Type: application/json" \
  -d '{"plant_id": "plant_001"}'
```

**Check Output Table:**
```sql
-- This is your OUTPUT TABLE - shows AI analysis
SELECT 
    plant_id,
    health_status,
    health_score,
    detected_disease,
    watering_recommendation,
    ai_provider,
    analysis_timestamp
FROM plant_analysis_results 
WHERE plant_id = 'plant_001'
ORDER BY analysis_timestamp DESC;

-- Should show:
-- plant_id  | health_status | health_score | detected_disease | watering_recommendation | ...
-- plant_001 | healthy       | 85.5         | NULL             | Keep soil moist...      | ...
```

---

## 📋 Complete Table Reference

### **TABLE 1: `plants` (INPUT)**
```
┌─────────────────────────────────────────┐
│           PLANTS TABLE                  │
├─────────────────────────────────────────┤
│ Fields:                                 │
│ • id (INTEGER) - Primary Key            │
│ • plant_id (VARCHAR) - Unique Identifier│
│ • plant_name (VARCHAR) - Optional Name  │
│ • created_on (TIMESTAMP)                │
│ • updated_on (TIMESTAMP)                │
└─────────────────────────────────────────┘

Sample Data:
┌────┬────────────┬──────────────┐
│ id │ plant_id   │ plant_name   │
├────┼────────────┼──────────────┤
│ 1  │ plant_001  │ Tomato       │
│ 2  │ plant_002  │ Lettuce      │
│ 3  │ plant_003  │ Basil        │
└────┴────────────┴──────────────┘
```

---

### **TABLE 2: `sensor_data` (INPUT - OPTIONAL)**
```
┌──────────────────────────────────────────────┐
│         SENSOR_DATA TABLE (OPTIONAL)         │
├──────────────────────────────────────────────┤
│ Fields:                                      │
│ • id (INTEGER) - Primary Key                │
│ • plant_id (VARCHAR) - Foreign Key           │
│ • temperature (FLOAT)                       │
│ • humidity (FLOAT)                          │
│ • soil_moisture (FLOAT)                     │
│ • input_source (VARCHAR) - 'USER' or 'RPI' │
│ • disease_info (TEXT) - Optional            │
│ • created_on (TIMESTAMP)                    │
└──────────────────────────────────────────────┘

Sample Data:
┌────┬───────────┬──────────┬─────────┬──────────────┬──────────────┐
│ id │ plant_id  │ temp (°C)│ humidity│ soil_moisture│ input_source │
├────┼───────────┼──────────┼─────────┼──────────────┼──────────────┤
│ 1  │ plant_001 │ 25.5     │ 65      │ 75           │ USER         │
│ 2  │ plant_001 │ 26.0     │ 64      │ 73           │ RPI          │
│ 3  │ plant_002 │ 22.3     │ 70      │ 80           │ USER         │
└────┴───────────┴──────────┴─────────┴──────────────┴──────────────┘
```

---

### **TABLE 3: `plant_analysis_results` (OUTPUT) ⭐**
```
┌───────────────────────────────────────────────────────┐
│        PLANT_ANALYSIS_RESULTS TABLE (OUTPUT)          │ ← AI RESULTS
├───────────────────────────────────────────────────────┤
│ Health Analysis Fields:                               │
│ • plant_id, health_status, health_score              │
│ • confidence_score, detected_disease                 │
│                                                       │
│ AI Recommendations:                                  │
│ • watering_recommendation                            │
│ • fertilization_recommendation                       │
│ • pest_control_recommendation                        │
│ • general_care_tips                                  │
│                                                       │
│ Provider Info:                                       │
│ • ai_provider, ai_model, processing_time_ms         │
│                                                       │
│ Timing:                                              │
│ • analysis_timestamp, created_at, updated_at        │
└───────────────────────────────────────────────────────┘

Sample Data with AI Analysis:
┌───────────┬─────────────┬──────────┬──────────────────┐
│plant_id   │health_status│health_sco│detected_disease  │
├───────────┼─────────────┼──────────┼──────────────────┤
│plant_001  │ healthy     │ 85.5     │ NULL             │
│plant_002  │ dehydrated  │ 45.0     │ NULL             │
│plant_001  │ diseased    │ 32.0     │ Powdery Mildew   │
└───────────┴─────────────┴──────────┴──────────────────┘

Recommendations:
┌────────────────────┬──────────────────────────────────┐
│ Watering           │ Keep soil moist (60-80% moisture)│
│ Fertilization      │ Apply balanced NPK every 2 weeks │
│ Pest Control       │ Use neem oil for mildew          │
│ General Tips       │ Ensure 6+ hours of sunlight      │
└────────────────────┴──────────────────────────────────┘
```

---

### **TABLE 4: `alerts` (SYSTEM)**
```
┌─────────────────────────────────────────┐
│        ALERTS TABLE (SYSTEM)            │
├─────────────────────────────────────────┤
│ Fields:                                 │
│ • plant_id, title, description          │
│ • severity - 'low', 'medium', 'high'   │
│ • alert_type - 'disease', 'sensor'     │
│ • is_resolved - 0 (open) or 1 (fixed)  │
│ • created_at, resolved_at               │
└─────────────────────────────────────────┘

Sample Critical Alert:
┌──────────────────────────────────────────┐
│ Plant ID: plant_001                      │
│ Title: Urgent - Disease Detected         │
│ Description: Powdery mildew on leaves    │
│ Severity: HIGH                           │
│ Created: 2026-04-19 11:30:00             │
│ Status: UNRESOLVED                       │
└──────────────────────────────────────────┘
```

---

## 🔄 Data Flow Visualization

```
USER ADDS PLANT
    ↓
┌─────────────────────┐
│   plants TABLE      │ ← Input
│ (plant_001 added)   │
└──────────┬──────────┘
           ↓
    (Optional: User submits sensor data)
           ↓
┌─────────────────────┐
│  sensor_data TABLE  │ ← Input (Optional)
│  (temp, humidity...)│
└──────────┬──────────┘
           ↓
    (AI Analysis runs)
           ↓
┌─────────────────────────┐
│ plant_analysis_results  │ ← OUTPUT ⭐
│ (health status, remedies)
│ (AI recommendations)    │
└────────────┬────────────┘
             ↓
      DASHBOARD SHOWS:
      ✓ Health Badges
      ✓ Care Recommendations
      ✓ Analysis Results
```

---

## 🛠️ How to Check Databricks Directly

### **Option 1: Databricks SQL Editor**
1. Go to https://your-workspace.cloud.databricks.com
2. Click "SQL Editor"
3. Run: `SELECT * FROM plants;`

### **Option 2: Databricks CLI**
```bash
# List tables
databricks tables list --catalog=main --schema=agriculture_db

# Query data
databricks sql --query "SELECT * FROM agriculture_db.plants LIMIT 10"
```

### **Option 3: Python Script**
```python
from databricks import sql

conn = sql.connect(
    host="your-workspace.cloud.databricks.com",
    http_path="/sql/1.0/warehouses/warehouse-id",
    auth_type="pat",
    token="your-token"
)
cursor = conn.cursor()
cursor.execute("SELECT * FROM agriculture_db.plants")
for row in cursor.fetchall():
    print(row)
conn.close()
```

---

## ✨ What to Expect

| After What? | Check What? | Where? | Result |
|------------|------------|--------|--------|
| Add Plant | Plant record exists | `plants` table | 1 row with plant_id |
| Add Sensor Data | Readings stored | `sensor_data` table | Multiple readings per plant |
| Run AI Analysis | Analysis results | `plant_analysis_results` table | Health status, disease, remedies |
| Get Alerts | Critical issues | `alerts` table | Severity level, description |

---

## 📱 API Health Check

```bash
# API Status
curl http://127.0.0.1:8000/health

# Get All Endpoints
curl http://127.0.0.1:8000/docs

# Get Plants
curl http://127.0.0.1:8000/api/plants

# Get Analysis Results Summary
curl http://127.0.0.1:8000/api/analysis-results/healthstatus/summary
```

---

## 🎯 Your Next Steps

1. ✅ Backend is running
2. ⏭️ **Add a plant via UI or API**
3. ⏭️ **(Optional) Submit sensor data**
4. ⏭️ **Run AI analysis**
5. ⏭️ **Check results in Databricks**
6. ⏭️ **View recommendations on Dashboard**

Ready? Start with: `curl -X POST http://127.0.0.1:8000/api/plants ...`

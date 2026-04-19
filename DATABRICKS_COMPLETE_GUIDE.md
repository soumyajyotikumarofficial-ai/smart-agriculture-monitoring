# 🔗 Databricks Access Guide - Connected Tables by plant_id

## 📊 Table Relationships (All Connected by plant_id)

```
┌──────────────────────┐
│   plants (PRIMARY)   │  plant_id (UNIQUE KEY)
├──────────────────────┤
│ id (PK)              │
│ plant_id (FK key) ◄──┼──┐
│ plant_name           │  │
│ created_on           │  │
│ updated_on           │  │
└──────────────────────┘  │
                          │
       ┌──────────────────┼──────────────────┬─────────────────┐
       │                  │                  │                 │
       ▼                  ▼                  ▼                 ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│  sensor_data     │ │ plant_analysis   │ │    alerts        │
│  (INPUT)         │ │   _results       │ │  (SYSTEM)        │
│                  │ │  (OUTPUT) ⭐      │ │                  │
├──────────────────┤ ├──────────────────┤ ├──────────────────┤
│ id (PK)          │ │ id (PK)          │ │ id (PK)          │
│ plant_id (FK) ◄──┼─╫─plant_id (FK) ◄──╫─plant_id (FK) ◄───┤
│ temperature      │ │ health_status    │ │ title            │
│ humidity         │ │ health_score     │ │ severity         │
│ soil_moisture    │ │ detected_disease │ │ description      │
│ input_source     │ │ watering_rec.    │ │ is_resolved      │
│ disease_info     │ │ fertilization_.. │ │ created_at       │
│ created_on       │ │ pest_control_rec │ │ resolved_at      │
│ updated_on       │ │ general_care_tips│ │                  │
│                  │ │ ai_provider      │ │                  │
│                  │ │ analysis_time    │ │                  │
│                  │ │ created_at       │ │                  │
└──────────────────┘ └──────────────────┘ └──────────────────┘

FK = Foreign Key (Linked)
PK = Primary Key (Unique Identifier)
```

---

## 🌐 How to Access in Databricks

### **Step 1: Go to Databricks**

**Link**: https://accounts.databricks.com/

1. Log in with your Databricks account
2. Select your workspace
3. Click "SQL Editor" in the left sidebar

---

### **Step 2: Create a Database/Schema** (If Not Exists)

In the SQL Editor, run:
```sql
CREATE SCHEMA IF NOT EXISTS agriculture_db;
USE agriculture_db;
```

---

### **Step 3: Create Tables with Foreign Keys**

Copy and paste these SQL commands in Databricks SQL Editor:

#### **Table 1: Create `plants` Table**
```sql
CREATE TABLE IF NOT EXISTS agriculture_db.plants (
    id INT NOT NULL,
    plant_id VARCHAR(50) NOT NULL UNIQUE,
    plant_name VARCHAR(100),
    created_on TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_on TIMESTAMP,
    PRIMARY KEY (id)
);

-- Create index for fast lookups
CREATE INDEX IF NOT EXISTS idx_plants_plant_id ON agriculture_db.plants(plant_id);
```

**Click "Run"** (▶️) to execute

---

#### **Table 2: Create `sensor_data` Table**
```sql
CREATE TABLE IF NOT EXISTS agriculture_db.sensor_data (
    id INT NOT NULL,
    plant_id VARCHAR(50) NOT NULL,
    temperature FLOAT,
    humidity FLOAT,
    soil_moisture FLOAT,
    input_source VARCHAR(10),
    disease_info STRING,
    created_on TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_on TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT fk_sensor_plant FOREIGN KEY (plant_id) REFERENCES agriculture_db.plants(plant_id)
);

-- Create index for fast lookups
CREATE INDEX IF NOT EXISTS idx_sensor_plant_id ON agriculture_db.sensor_data(plant_id);
```

**Click "Run"** (▶️) to execute

---

#### **Table 3: Create `plant_analysis_results` Table**
```sql
CREATE TABLE IF NOT EXISTS agriculture_db.plant_analysis_results (
    id INT NOT NULL,
    plant_id VARCHAR(50) NOT NULL,
    temperature FLOAT,
    humidity FLOAT,
    soil_moisture FLOAT,
    input_source VARCHAR(20),
    health_status VARCHAR(20) NOT NULL,
    health_score FLOAT,
    confidence_score FLOAT,
    detected_disease STRING,
    watering_recommendation STRING,
    fertilization_recommendation STRING,
    pest_control_recommendation STRING,
    general_care_tips STRING,
    ai_provider VARCHAR(50),
    ai_model VARCHAR(100),
    processing_time_ms INT,
    analysis_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT fk_analysis_plant FOREIGN KEY (plant_id) REFERENCES agriculture_db.plants(plant_id)
);

-- Create index for fast lookups
CREATE INDEX IF NOT EXISTS idx_analysis_plant_id ON agriculture_db.plant_analysis_results(plant_id);
```

**Click "Run"** (▶️) to execute

---

#### **Table 4: Create `alerts` Table**
```sql
CREATE TABLE IF NOT EXISTS agriculture_db.alerts (
    id INT NOT NULL,
    plant_id VARCHAR(50) NOT NULL,
    title VARCHAR(200),
    description STRING,
    severity VARCHAR(20),
    alert_type VARCHAR(50),
    is_resolved INT DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT fk_alerts_plant FOREIGN KEY (plant_id) REFERENCES agriculture_db.plants(plant_id)
);

-- Create index for fast lookups
CREATE INDEX IF NOT EXISTS idx_alerts_plant_id ON agriculture_db.alerts(plant_id);
```

**Click "Run"** (▶️) to execute

---

## 🔍 Access Your Data - Example Queries

### **Query 1: View All Plants**
```sql
SELECT * FROM agriculture_db.plants;
```

**Expected Output:**
```
id | plant_id    | plant_name      | created_on
1  | plant_001   | Tomato          | 2026-04-19
2  | plant_002   | Lettuce         | 2026-04-19
3  | plant_003   | Basil           | 2026-04-19
```

---

### **Query 2: Get All Data for ONE Plant (JOINED)**
```sql
-- Complete plant profile with all related data
SELECT 
    p.plant_id,
    p.plant_name,
    COUNT(DISTINCT sd.id) as sensor_readings_count,
    COUNT(DISTINCT par.id) as analysis_count,
    COUNT(DISTINCT a.id) as alerts_count,
    MAX(sd.created_on) as last_sensor_reading,
    MAX(par.analysis_timestamp) as last_analysis,
    MAX(a.created_at) as last_alert
FROM agriculture_db.plants p
LEFT JOIN agriculture_db.sensor_data sd ON p.plant_id = sd.plant_id
LEFT JOIN agriculture_db.plant_analysis_results par ON p.plant_id = par.plant_id
LEFT JOIN agriculture_db.alerts a ON p.plant_id = a.plant_id
GROUP BY p.plant_id, p.plant_name
ORDER BY p.created_on DESC;
```

---

### **Query 3: Get Latest Analysis for Each Plant**
```sql
-- Shows latest health status, score, and AI recommendations
SELECT 
    p.plant_id,
    p.plant_name,
    par.health_status,
    par.health_score,
    par.detected_disease,
    par.watering_recommendation,
    par.fertilization_recommendation,
    par.pest_control_recommendation,
    par.ai_provider,
    par.analysis_timestamp
FROM agriculture_db.plants p
INNER JOIN (
    SELECT 
        plant_id,
        MAX(analysis_timestamp) as latest_timestamp
    FROM agriculture_db.plant_analysis_results
    GROUP BY plant_id
) latest ON p.plant_id = latest.plant_id
INNER JOIN agriculture_db.plant_analysis_results par 
    ON p.plant_id = par.plant_id 
    AND latest.latest_timestamp = par.analysis_timestamp
ORDER BY par.analysis_timestamp DESC;
```

---

### **Query 4: Get Sensor Data for a Specific Plant**
```sql
-- View all sensor readings for plant_001
SELECT 
    p.plant_name,
    sd.temperature,
    sd.humidity,
    sd.soil_moisture,
    sd.input_source,
    sd.disease_info,
    sd.created_on
FROM agriculture_db.plants p
INNER JOIN agriculture_db.sensor_data sd ON p.plant_id = sd.plant_id
WHERE p.plant_id = 'plant_001'
ORDER BY sd.created_on DESC;
```

---

### **Query 5: Get Alerts for Plants with Issues**
```sql
-- See all unresolved alerts linked to plants
SELECT 
    p.plant_id,
    p.plant_name,
    a.title,
    a.description,
    a.severity,
    a.alert_type,
    a.created_at
FROM agriculture_db.plants p
INNER JOIN agriculture_db.alerts a ON p.plant_id = a.plant_id
WHERE a.is_resolved = 0
ORDER BY a.created_at DESC;
```

---

### **Query 6: Complete Plant Health Dashboard** ⭐
```sql
-- All-in-one query showing plant status and all related data
SELECT 
    p.plant_id,
    p.plant_name,
    -- Latest Sensor Data
    (SELECT sd.temperature FROM agriculture_db.sensor_data sd WHERE sd.plant_id = p.plant_id ORDER BY created_on DESC LIMIT 1) as latest_temperature,
    (SELECT sd.humidity FROM agriculture_db.sensor_data sd WHERE sd.plant_id = p.plant_id ORDER BY created_on DESC LIMIT 1) as latest_humidity,
    (SELECT sd.soil_moisture FROM agriculture_db.sensor_data sd WHERE sd.plant_id = p.plant_id ORDER BY created_on DESC LIMIT 1) as latest_soil_moisture,
    -- Latest Analysis
    (SELECT par.health_status FROM agriculture_db.plant_analysis_results par WHERE par.plant_id = p.plant_id ORDER BY analysis_timestamp DESC LIMIT 1) as health_status,
    (SELECT par.health_score FROM agriculture_db.plant_analysis_results par WHERE par.plant_id = p.plant_id ORDER BY analysis_timestamp DESC LIMIT 1) as health_score,
    (SELECT par.detected_disease FROM agriculture_db.plant_analysis_results par WHERE par.plant_id = p.plant_id ORDER BY analysis_timestamp DESC LIMIT 1) as detected_disease,
    (SELECT par.watering_recommendation FROM agriculture_db.plant_analysis_results par WHERE par.plant_id = p.plant_id ORDER BY analysis_timestamp DESC LIMIT 1) as care_recommendation,
    (SELECT par.ai_provider FROM agriculture_db.plant_analysis_results par WHERE par.plant_id = p.plant_id ORDER BY analysis_timestamp DESC LIMIT 1) as ai_provider,
    -- Unresolved Alerts Count
    (SELECT COUNT(*) FROM agriculture_db.alerts a WHERE a.plant_id = p.plant_id AND a.is_resolved = 0) as unresolved_alerts_count
FROM agriculture_db.plants p
ORDER BY p.created_on DESC;
```

---

## 🛠️ Step-by-Step Databricks Navigation

### **Option A: Using Databricks SQL Editor**

**Step 1: Log In**
- Go to: https://accounts.databricks.com/
- Click "Log in"
- Enter your credentials
- Select your workspace

**Step 2: Open SQL Editor**
- Click **"SQL Editor"** in left sidebar
- Or go to: `https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor`

**Step 3: Create Schema**
```sql
CREATE SCHEMA agriculture_db;
USE agriculture_db;
```

**Step 4: Create Tables**
- Copy the CREATE TABLE statements from above
- Paste in SQL Editor
- Click **"Run"** (▶️) button

**Step 5: View Tables**
- Click **"Schema Browser"** (left sidebar)
- Expand **"agriculture_db"**
- See: plants, sensor_data, plant_analysis_results, alerts

**Step 6: Run Queries**
- Paste any query from above
- Click **"Run"** (▶️)
- View results in the table below

---

### **Option B: Using Data Explorer (Visual)**

**Step 1: Open Data Explorer**
- Click **"Data"** in left sidebar
- Or go to: `https://YOUR-WORKSPACE.cloud.databricks.com/browse`

**Step 2: Navigate Database**
- Click **"Catalog"** 
- Find **"main"** (default catalog)
- Click **"agriculture_db"** schema
- See all tables listed

**Step 3: Browse Table Data**
- Click on any table name
- See column names and sample data
- Click **"Details"** tab to see schema

**Step 4: View Table Statistics**
- See row count, size, last update time
- View sample rows
- Check column types

---

### **Option C: Using Databricks CLI (Command Line)**

If you have Databricks CLI installed:

```bash
# List all databases
databricks databases list

# List tables in a schema
databricks tables list --catalog=main --schema=agriculture_db

# Query data
databricks sql --query "SELECT * FROM agriculture_db.plants LIMIT 10"

# Get table schema
databricks sql --query "DESCRIBE agriculture_db.plants"
```

---

## 🔗 Quick Links (Replace YOUR-WORKSPACE)

| Purpose | URL |
|---------|-----|
| **Databricks Home** | https://accounts.databricks.com/ |
| **SQL Editor** | https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor |
| **Data Explorer** | https://YOUR-WORKSPACE.cloud.databricks.com/browse |
| **Catalogs** | https://YOUR-WORKSPACE.cloud.databricks.com/data |
| **Query History** | https://YOUR-WORKSPACE.cloud.databricks.com/sql/history |
| **Create New Query** | https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor |

---

## 📱 Verify Foreign Keys Are Working

Run this query to verify relationships:

```sql
-- Check if foreign keys are properly set
SELECT 
    'plants' as parent_table,
    COUNT(*) as total_records
FROM agriculture_db.plants

UNION ALL

SELECT 
    'sensor_data' as table_name,
    COUNT(*) as total_records
FROM agriculture_db.sensor_data

UNION ALL

SELECT 
    'plant_analysis_results' as table_name,
    COUNT(*) as total_records
FROM agriculture_db.plant_analysis_results

UNION ALL

SELECT 
    'alerts' as table_name,
    COUNT(*) as total_records
FROM agriculture_db.alerts;
```

This shows how many records are in each table.

---

## ✅ Verify Relationships

Run this to check all plant_ids are in the parent table:

```sql
-- Check orphaned records (should return 0)
SELECT COUNT(*) as orphaned_sensor_records
FROM agriculture_db.sensor_data sd
WHERE sd.plant_id NOT IN (SELECT plant_id FROM agriculture_db.plants);

SELECT COUNT(*) as orphaned_analysis_records
FROM agriculture_db.plant_analysis_results par
WHERE par.plant_id NOT IN (SELECT plant_id FROM agriculture_db.plants);

SELECT COUNT(*) as orphaned_alert_records
FROM agriculture_db.alerts a
WHERE a.plant_id NOT IN (SELECT plant_id FROM agriculture_db.plants);
```

If all return 0, your foreign keys are working correctly! ✅

---

## 💡 Tips for Accessing Databricks

### **Save Favorite Queries**
1. Run a query you like
2. Click **"Save"** button (top right)
3. Name it (e.g., "Plant Health Dashboard")
4. Access later from **"Saved Queries"** sidebar

### **Create a Dashboard**
1. Run queries and save them
2. Go to **"Dashboards"** in left sidebar
3. Click **"Create Dashboard"**
4. Add your saved queries as widgets
5. Set auto-refresh interval

### **Set Up Alerts**
1. Save a query
2. Click **"Alert"** (top right)
3. Set condition (e.g., "when result is not empty")
4. Choose notification method (email, webhook)

### **Export Data**
1. Run query
2. Click **"Download"** (top right)
3. Choose format: CSV, JSON, Excel

---

## 🎯 Common Queries by Use Case

### **Check Health of All Plants**
```sql
SELECT p.plant_id, p.plant_name, par.health_status, par.health_score
FROM agriculture_db.plants p
LEFT JOIN agriculture_db.plant_analysis_results par ON p.plant_id = par.plant_id
WHERE par.analysis_timestamp = (
    SELECT MAX(analysis_timestamp) FROM agriculture_db.plant_analysis_results WHERE plant_id = p.plant_id
);
```

### **Find Diseased Plants**
```sql
SELECT DISTINCT p.plant_id, p.plant_name, par.detected_disease
FROM agriculture_db.plants p
INNER JOIN agriculture_db.plant_analysis_results par ON p.plant_id = par.plant_id
WHERE par.health_status = 'diseased'
ORDER BY par.analysis_timestamp DESC;
```

### **Get Care Recommendations**
```sql
SELECT p.plant_id, p.plant_name, par.watering_recommendation, par.fertilization_recommendation, par.pest_control_recommendation
FROM agriculture_db.plants p
INNER JOIN agriculture_db.plant_analysis_results par ON p.plant_id = par.plant_id
WHERE par.analysis_timestamp = (
    SELECT MAX(analysis_timestamp) FROM agriculture_db.plant_analysis_results WHERE plant_id = p.plant_id
);
```

---

## 🆘 Troubleshooting

**Q: Foreign keys not enforced?**
- Databricks enforces referential integrity at the logical level
- Check for orphaned records using the verification query above

**Q: Query takes too long?**
- Add LIMIT clause to test first
- Use indexes on plant_id (already created)
- Use WHERE filters by plant_id

**Q: Can't see my tables?**
- Verify schema exists: `SELECT * FROM agriculture_db.plants;`
- Check database permissions
- Refresh SQL Editor (F5)

**Q: Getting NULL values in joins?**
- Use LEFT JOIN to see all plants
- Check if data exists: `SELECT COUNT(*) FROM sensor_data;`

---

## 🎓 Learn More

- **Databricks Documentation**: https://docs.databricks.com/
- **SQL Reference**: https://docs.databricks.com/sql/language-manual/
- **Foreign Keys**: https://docs.databricks.com/sql/language-manual/sql-ref-syntax-ddl-constraint-table.html

**Your database is now fully connected and ready to query!** 🎉

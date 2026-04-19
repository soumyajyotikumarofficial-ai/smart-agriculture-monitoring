# 🔗 Table Relationships & Navigation Visual Guide

## 📊 Full Database Diagram with Relationships

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    SMART AGRICULTURE DATABASE STRUCTURE                       ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  ┌─────────────────────────────────────────┐                                ║
║  │        PLANTS TABLE (PRIMARY)           │                                ║
║  ├─────────────────────────────────────────┤                                ║
║  │ PK: id                                  │                                ║
║  │ UNIQUE: plant_id (String)              │◄──┐ Referenced by All Tables  ║
║  │         plant_name (String)             │   │                            ║
║  │         created_on (Timestamp)          │   │                            ║
║  │         updated_on (Timestamp)          │   │                            ║
║  └─────────────────────────────────────────┘   │                            ║
║                                                 │                            ║
║  ┌──────────────────────────────────────────┐  │                            ║
║  │    SENSOR_DATA TABLE (INPUT)             │  │                            ║
║  ├──────────────────────────────────────────┤  │                            ║
║  │ PK: id                                   │  │                            ║
║  │ FK: plant_id ──────────────────────────────┤ (Stores readings)           ║
║  │     temperature (Float)                  │  │                            ║
║  │     humidity (Float)                     │  │                            ║
║  │     soil_moisture (Float)                │  │                            ║
║  │     input_source (USER or RPI)           │  │                            ║
║  │     disease_info (Optional)              │  │                            ║
║  │     created_on, updated_on               │  │                            ║
║  └──────────────────────────────────────────┘  │                            ║
║                                                 │                            ║
║  ┌──────────────────────────────────────────┐  │                            ║
║  │ PLANT_ANALYSIS_RESULTS TABLE (OUTPUT) ⭐ │  │                            ║
║  ├──────────────────────────────────────────┤  │                            ║
║  │ PK: id                                   │  │                            ║
║  │ FK: plant_id ──────────────────────────────┤ (AI Analysis Output)        ║
║  │     health_status (String)               │  │                            ║
║  │     health_score (Float 0-100)           │  │                            ║
║  │     detected_disease (String)            │  │                            ║
║  │     watering_recommendation              │  │                            ║
║  │     fertilization_recommendation         │  │                            ║
║  │     pest_control_recommendation          │  │                            ║
║  │     general_care_tips                    │  │                            ║
║  │     ai_provider (GEMINI or GROQ)         │  │                            ║
║  │     analysis_timestamp                   │  │                            ║
║  └──────────────────────────────────────────┘  │                            ║
║                                                 │                            ║
║  ┌──────────────────────────────────────────┐  │                            ║
║  │      ALERTS TABLE (SYSTEM)               │  │                            ║
║  ├──────────────────────────────────────────┤  │                            ║
║  │ PK: id                                   │  │                            ║
║  │ FK: plant_id ──────────────────────────────┤ (Health Alerts)             ║
║  │     title (String)                       │  │                            ║
║  │     description (String)                 │  │                            ║
║  │     severity (low|medium|high|critical)  │  │                            ║
║  │     is_resolved (0 or 1)                 │  │                            ║
║  │     created_at, resolved_at              │  │                            ║
║  └──────────────────────────────────────────┘  │                            ║
║                                                 │                            ║
║  PK = Primary Key │ FK = Foreign Key ──────────┘                            ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

## 🌐 Step-by-Step Databricks Navigation

### **STEP 1: Log In to Databricks**

```
🔗 URL: https://accounts.databricks.com/

┌─────────────────────────────────┐
│   Databricks Login Page          │
├─────────────────────────────────┤
│ Email: [your-email@...]  │       │
│ Password: [........]     │       │
│                          │       │
│ [Login Button]           │       │
└─────────────────────────────────┘
         ↓
   (Select Workspace)
         ↓
   ✅ You're in!
```

**What you'll see:**
- Main Workspace Home
- Left sidebar with menu options
- "SQL Editor" option visible

---

### **STEP 2: Open SQL Editor**

```
Left Sidebar:
┌─────────────────────┐
│ 🏠 Home             │
│ 📊 SQL Editor       │◄── CLICK HERE
│ 📁 Data             │
│ 💾 Warehouse        │
│ ⚙️  Settings        │
└─────────────────────┘

Or Direct URL:
https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor
```

**What you'll see after clicking:**
- Blank SQL editor (text area)
- "Run" button (blue triangle ▶️)
- Query results section below

---

### **STEP 3: Create Database Schema**

**In SQL Editor, paste:**
```sql
CREATE SCHEMA IF NOT EXISTS agriculture_db;
USE agriculture_db;
```

**Click "Run" (▶️) button**

**Result:**
```
✅ Command succeeded
Schema 'agriculture_db' created successfully
```

---

### **STEP 4: Create Four Tables**

**For each table below, copy the SQL code → paste into editor → click Run**

#### **Table 1: `plants`**
```
┌─ SQL Editor ──────────────────────────────┐
│ CREATE TABLE IF NOT EXISTS                 │
│ agriculture_db.plants (...)                │
│                                             │
│ [Run] [Save] [Format] ... ▼                │
└─────────────────────────────────────────┘
         ↓ CLICK RUN
┌─────────────────────────────────┐
│ ✅ Command succeeded             │
│ Table agriculture_db.plants      │
│ created successfully             │
└─────────────────────────────────┘
```

**Repeat for:**
- sensor_data
- plant_analysis_results
- alerts

---

### **STEP 5: View Tables in Schema Browser**

**Left Sidebar:**
```
📁 Data
  ├─ Catalogs
  │  └─ main (default catalog)
  │     └─ agriculture_db ◄── Click to expand
  │        ├─ plants
  │        ├─ sensor_data
  │        ├─ plant_analysis_results ⭐
  │        └─ alerts
```

**Click any table to see:**
- Column names
- Data types
- Sample rows
- Row count

---

### **STEP 6: Run Queries to View Data**

**Query 1: View Plant List**
```sql
SELECT * FROM agriculture_db.plants;
```

**Result in Databricks:**
```
┌────┬──────────────┬─────────────┬────────────────┐
│ id │ plant_id     │ plant_name  │ created_on     │
├────┼──────────────┼─────────────┼────────────────┤
│ 1  │ plant_001    │ Tomato      │ 2026-04-19...  │
│ 2  │ plant_002    │ Lettuce     │ 2026-04-19...  │
│ 3  │ plant_003    │ Basil       │ 2026-04-19...  │
└────┴──────────────┴─────────────┴────────────────┘
```

---

### **STEP 7: Run a Joined Query**

**Query: Get Plant with All Related Data**
```sql
SELECT 
    p.plant_id,
    p.plant_name,
    COUNT(DISTINCT sd.id) as sensor_readings,
    COUNT(DISTINCT par.id) as analyses,
    COUNT(DISTINCT a.id) as alerts
FROM agriculture_db.plants p
LEFT JOIN agriculture_db.sensor_data sd ON p.plant_id = sd.plant_id
LEFT JOIN agriculture_db.plant_analysis_results par ON p.plant_id = par.plant_id
LEFT JOIN agriculture_db.alerts a ON p.plant_id = a.plant_id
GROUP BY p.plant_id, p.plant_name;
```

**Result in Databricks:**
```
┌──────────────┬─────────────┬──────────────┬───────────┬────────┐
│ plant_id     │ plant_name  │ sensor_rdngs │ analyses  │ alerts │
├──────────────┼─────────────┼──────────────┼───────────┼────────┤
│ plant_001    │ Tomato      │ 5            │ 2         │ 1      │
│ plant_002    │ Lettuce     │ 3            │ 1         │ 0      │
│ plant_003    │ Basil       │ 0            │ 0         │ 0      │
└──────────────┴─────────────┴──────────────┴───────────┴────────┘

Shows:
✅ plant_001 has 5 sensor readings
✅ plant_001 has 2 analyses
✅ plant_001 has 1 alert
```

---

## 🎨 Databricks UI Walkthrough

### **SQL Editor Full Layout**

```
┌─────────────────────────────────────────────────────────────┐
│ Databricks SQL Editor                                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Left Sidebar          │ SQL Editor Area                    │
│ ┌─────────────────┐  │ ┌─────────────────────────────┐   │
│ │ 📁 Data Browser │  │ │ SELECT * FROM plants;       │   │
│ │ - Catalogs      │  │ │                             │   │
│ │ - agriculture_db│  │ │ [Run ▶️] [Save] [Share] ... │   │
│ │   - plants      │  │ └─────────────────────────────┘   │
│ │   - sensor_data │  │                                    │
│ │   - analysis... │  │ Results Section                    │
│ │   - alerts      │  │ ┌─────────────────────────────┐   │
│ │                 │  │ │ plant_id │ plant_name │     │   │
│ │ 💾 Warehouse    │  │ │ plant_001│ Tomato     │ ...  │   │
│ │ 🛠️  Settings     │  │ │ plant_002│ Lettuce    │ ...  │   │
│ │                 │  │ │ plant_003│ Basil      │ ...  │   │
│ └─────────────────┘  │ └─────────────────────────────┘   │
│                      │                                    │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 Common Tasks in Databricks UI

### **Task 1: Save a Query**

**Steps:**
1. Write your query in SQL Editor
2. Click **"Save"** button (top right)
3. Enter name: "Plant Health Dashboard"
4. Click **"Save Query"**

**Access saved query:**
- Look in left sidebar
- Under **"Saved Queries"**
- Click to run anytime

---

### **Task 2: Create a Dashboard**

**Steps:**
1. Click **"Dashboards"** in left sidebar
2. Click **"Create Dashboard"**
3. Name it: "Agriculture Monitoring"
4. Click **"Create"**
5. Click **"Add"** and select your saved queries
6. Arrange widgets
7. Click **"Publish"**

---

### **Task 3: Export Query Results**

**Steps:**
1. Run your query
2. Click **"Download"** button (top right of results)
3. Choose format:
   - CSV (Excel compatible)
   - JSON (For APIs)
   - Parquet (Big data format)

---

### **Task 4: View Table Schema**

**Steps:**
1. Click **"Data"** in left sidebar
2. Navigate: main → agriculture_db
3. Click on table name (e.g., "plants")
4. See:
   - Column names
   - Data types
   - Nullable status
   - Sample data

---

## 🔍 How Foreign Keys Work in Databricks

### **Foreign Key Constraint Example**

When you create these tables:

```sql
-- Parent Table
CREATE TABLE agriculture_db.plants (
    plant_id VARCHAR(50) PRIMARY KEY,
    plant_name VARCHAR(100)
);

-- Child Table (references parent)
CREATE TABLE agriculture_db.sensor_data (
    plant_id VARCHAR(50),
    temperature FLOAT,
    CONSTRAINT fk_sensor FOREIGN KEY (plant_id) 
    REFERENCES agriculture_db.plants(plant_id)
);
```

**What happens:**
- Every `sensor_data.plant_id` must exist in `plants.plant_id`
- You can't insert data into `sensor_data` with non-existent `plant_id`
- ✅ Ensures data consistency

### **Query with Foreign Keys** (Shows Relationships)

```sql
-- This works (all sensor_data rows have valid plants)
SELECT 
    p.plant_name,
    sd.temperature,
    sd.created_on
FROM agriculture_db.plants p
INNER JOIN agriculture_db.sensor_data sd 
    ON p.plant_id = sd.plant_id;

-- This checks for orphaned records (should return 0)
SELECT COUNT(*) as orphaned_records
FROM agriculture_db.sensor_data sd
WHERE sd.plant_id NOT IN (SELECT plant_id FROM agriculture_db.plants);
```

---

## 📱 Direct URLs for Your Workspace

**Replace `YOUR-WORKSPACE` with your actual workspace name**

| Feature | URL |
|---------|-----|
| **SQL Editor** | https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor |
| **Data Explorer** | https://YOUR-WORKSPACE.cloud.databricks.com/browse |
| **Dashboards** | https://YOUR-WORKSPACE.cloud.databricks.com/dashboards |
| **Notebooks** | https://YOUR-WORKSPACE.cloud.databricks.com/notebooks |
| **Workflows** | https://YOUR-WORKSPACE.cloud.databricks.com/jobs |
| **Workspace Admin** | https://YOUR-WORKSPACE.cloud.databricks.com/admin/users |

---

## 🎯 Quick Verification Steps

### **Step 1: Verify Tables Exist**
```sql
-- In SQL Editor, run:
SHOW TABLES IN agriculture_db;

-- Result should show 4 tables:
-- plants
-- sensor_data
-- plant_analysis_results
-- alerts
```

### **Step 2: Verify Foreign Keys**
```sql
-- Check for broken relationships:
SELECT COUNT(*) as orphaned_sensor
FROM agriculture_db.sensor_data
WHERE plant_id NOT IN (SELECT plant_id FROM agriculture_db.plants);

-- Should return: 0 (no orphans)
```

### **Step 3: Verify Data Structure**
```sql
-- Check table structure:
DESCRIBE FORMATTED agriculture_db.plants;
DESCRIBE FORMATTED agriculture_db.sensor_data;
DESCRIBE FORMATTED agriculture_db.plant_analysis_results;
DESCRIBE FORMATTED agriculture_db.alerts;

-- Shows all columns, types, and constraints
```

---

## 🚀 Next Steps After Setup

1. ✅ Create all 4 tables in Databricks
2. ✅ Verify foreign keys are working
3. ⏭️ Insert sample data using your backend API
4. ⏭️ Run analysis queries to view relationships
5. ⏭️ Create dashboards in Databricks UI
6. ⏭️ Set up automated alerts on important metrics

---

## 💡 Pro Tips

**Tip 1: Use Aliases in Joins**
```sql
-- Good (clear and readable)
SELECT p.plant_name, sd.temperature
FROM agriculture_db.plants p
JOIN agriculture_db.sensor_data sd ON p.plant_id = sd.plant_id;

-- Avoid (hard to read)
SELECT plants.plant_name, sensor_data.temperature
FROM agriculture_db.plants
JOIN agriculture_db.sensor_data ON plants.plant_id = sensor_data.plant_id;
```

**Tip 2: Always Filter by plant_id**
```sql
-- Fast (uses index on plant_id)
SELECT * FROM agriculture_db.sensor_data 
WHERE plant_id = 'plant_001';

-- Slow (full table scan)
SELECT * FROM agriculture_db.sensor_data
WHERE plant_name = 'Tomato';
```

**Tip 3: Use CTE for Complex Queries**
```sql
-- Makes logic clearer
WITH latest_analysis AS (
    SELECT DISTINCT ON (plant_id) *
    FROM agriculture_db.plant_analysis_results
    ORDER BY plant_id, analysis_timestamp DESC
)
SELECT * FROM latest_analysis
WHERE health_status = 'diseased';
```

---

**You now have a fully connected database with all relationships set up in Databricks!** 🎉

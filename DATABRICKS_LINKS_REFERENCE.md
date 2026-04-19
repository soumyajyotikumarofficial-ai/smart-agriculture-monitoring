# 🔗 Databricks Connection & Links Reference

## 🌐 Your Databricks Links

### **Get Your Workspace URL**

1. Go to: https://accounts.databricks.com/
2. Log in
3. You'll see your workspace name and URL
4. Your URL looks like: `https://YOUR-WORKSPACE.cloud.databricks.com/`

**Find YOUR-WORKSPACE:**
- It's shown in the browser URL bar
- Example: `https://adb-123456789.cloud.databricks.com/`
- Your workspace name: `adb-123456789`

---

## 🔗 Direct Access Links

**Replace `YOUR-WORKSPACE` with your actual workspace identifier**

### **Main Interfaces**

| Feature | URL | Purpose |
|---------|-----|---------|
| **Home** | https://YOUR-WORKSPACE.cloud.databricks.com/ | Workspace home |
| **SQL Editor** | https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor | Write & run SQL |
| **Data Catalog** | https://YOUR-WORKSPACE.cloud.databricks.com/browse | Browse tables/schemas |
| **Dashboards** | https://YOUR-WORKSPACE.cloud.databricks.com/dashboards | Create visual dashboards |
| **Notebooks** | https://YOUR-WORKSPACE.cloud.databricks.com/notebooks | Python/SQL notebooks |
| **Workflows** | https://YOUR-WORKSPACE.cloud.databricks.com/jobs | Scheduled jobs |
| **Settings** | https://YOUR-WORKSPACE.cloud.databricks.com/admin | Workspace settings |

### **Data Management**

| Task | URL |
|------|-----|
| **Browse Catalogs** | https://YOUR-WORKSPACE.cloud.databricks.com/data |
| **Create New Table** | https://YOUR-WORKSPACE.cloud.databricks.com/data?create_schema=true |
| **Upload Files** | https://YOUR-WORKSPACE.cloud.databricks.com/unity/catalogs |
| **View Query History** | https://YOUR-WORKSPACE.cloud.databricks.com/sql/history |

### **User & Admin**

| Task | URL |
|------|-----|
| **User Settings** | https://YOUR-WORKSPACE.cloud.databricks.com/user/account |
| **API Tokens** | https://YOUR-WORKSPACE.cloud.databricks.com/user/account/tokens |
| **Workspace Admin** | https://YOUR-WORKSPACE.cloud.databricks.com/admin/users |

---

## 📍 Find Your Workspace Details

**In Databricks Web UI:**

```
Top Right Corner:
┌──────────────────────────┐
│ 👤 [Your Name] ▼         │
│ ├─ Profile               │
│ ├─ Account               │
│ ├─ Sign Out              │
└──────────────────────────┘

OR

Click Settings Gear Icon ⚙️
  → Workspace Settings
  → You'll see:
    - Workspace Name
    - Workspace URL
```

---

## 🔐 Generate & Store API Token

**Required for Backend Connection**

### **Step 1: Get API Token**

1. Go to: https://YOUR-WORKSPACE.cloud.databricks.com/user/account/tokens
2. Click **"Generate New Token"**
3. Name: "SmartAgriculture-Backend"
4. Click **"Generate"**
5. **COPY the token** (shown once, won't appear again!)

### **Step 2: Store in Backend `.env`**

Create/update file: `backend/.env`

```env
# Databricks Configuration
USE_DATABRICKS=true
DATABRICKS_HOST=YOUR-WORKSPACE.cloud.databricks.com
DATABRICKS_TOKEN=dapi1234567890abcdefghijk
DATABASE_URL=postgresql://token:YOUR-TOKEN@YOUR-WORKSPACE.cloud.databricks.com:443/agriculture_db?sslmode=require

# Alternative (more secure):
# Store in environment variables instead
export DATABRICKS_HOST="YOUR-WORKSPACE.cloud.databricks.com"
export DATABRICKS_TOKEN="dapi1234567890abcdefghijk"
```

### **Step 3: Use in Python**

```python
# backend/config.py

from sqlalchemy import create_engine
import os

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

engine = create_engine(
    f"postgresql://token:{DATABRICKS_TOKEN}@{DATABRICKS_HOST}:443/agriculture_db?sslmode=require"
)
```

---

## 📋 SQL Editor Navigation

### **Quick SQL Editor URL**

Direct link to SQL Editor:
```
https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor
```

### **Creating a Query**

**Step-by-step:**

1. **Go to SQL Editor**
   ```
   URL: https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor
   ```

2. **Left Panel - Schema Browser**
   ```
   ├─ Catalogs
   │  └─ main (default catalog)
   │     └─ agriculture_db
   │        ├─ plants
   │        ├─ sensor_data
   │        ├─ plant_analysis_results ⭐
   │        └─ alerts
   ```

3. **Center - SQL Editor**
   ```
   SELECT * FROM agriculture_db.plants;
   ```

4. **Run Button**
   ```
   Click ▶️ (Blue play button)
   ```

5. **Results Below**
   ```
   ┌─────────────────────────────────┐
   │ Results (updated automatically) │
   │ Shows your data                 │
   └─────────────────────────────────┘
   ```

---

## 📊 Create Databricks Dashboard

### **Link to Create Dashboard**
```
https://YOUR-WORKSPACE.cloud.databricks.com/dashboards?create=true
```

### **Steps to Create**

1. **Go to Dashboards**
   - Click **"Dashboards"** in left sidebar
   - Or: https://YOUR-WORKSPACE.cloud.databricks.com/dashboards

2. **Create New**
   - Click **"Create Dashboard"**
   - Name: "Smart Agriculture Monitoring"

3. **Add Queries**
   - Click **"Edit"** (pencil icon)
   - Click **"Add"** → **"Visualization"**
   - Choose your saved query

4. **Configure Display**
   - Choose chart type (Table, Bar, Line, etc.)
   - Set auto-refresh (e.g., every 5 minutes)
   - Click **"Done"**

5. **Publish**
   - Click **"Publish"**
   - Dashboard is now live!

---

## 💾 Backup Your Token

**⚠️ IMPORTANT: Never share your token!**

```
Your Token Format:
dapi[NUMBERS]ABCDEFG...

Store safely in:
✅ .env file (never commit to git)
✅ Environment variables
✅ Password manager
✅ Secrets manager (AWS Secrets, Azure KeyVault, etc.)

❌ NOT in:
❌ GitHub
❌ Email
❌ Documentation
❌ Shared files
```

---

## 🔐 Database Connection String Formats

### **Option 1: Via Token (Recommended for Backend)**

```
postgresql://token:YOUR-TOKEN@YOUR-WORKSPACE.cloud.databricks.com:443/agriculture_db?sslmode=require
```

### **Option 2: Via Username/Password**

```
postgresql://USERNAME:PASSWORD@YOUR-WORKSPACE.cloud.databricks.com:443/agriculture_db
```

### **Option 3: Databricks Native Format**

```
databricks+pysqlx://token:YOUR-TOKEN@YOUR-WORKSPACE.cloud.databricks.com:443
```

---

## 🔗 View Your Tables in Data Browser

**Navigate to:**
```
https://YOUR-WORKSPACE.cloud.databricks.com/browse
```

**Then:**

1. Click **"Catalogs"** (left sidebar)
2. Click **"main"** (default catalog)
3. Click **"agriculture_db"** (our schema)
4. See all 4 tables:
   - `plants`
   - `sensor_data`
   - `plant_analysis_results`
   - `alerts`

**Click any table to see:**
- Column names
- Data types
- Sample data (first 100 rows)
- Table statistics (row count, size)

---

## 📜 SQL Query Shortcuts in Databricks

### **Quick Queries Menu**

In SQL Editor, common queries:

```
Click: [▼] Dropdown in Editor

Quick Options:
├─ New Query
├─ Save This Query
├─ Share Query
├─ Clear Editor
├─ View Query History
└─ Formatting Options
```

### **Keyboard Shortcuts**

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` (Windows) | Run Query |
| `Cmd+Enter` (Mac) | Run Query |
| `Ctrl+K` | Format Code |
| `Ctrl+/` | Toggle Comment |
| `Ctrl+L` | Select Line |

---

## 📱 Query Results Export

**After running a query:**

1. **Click Download** (⬇️ icon, top right of results)
2. **Choose Format:**
   - CSV (for Excel)
   - JSON (for APIs)
   - Parquet (for big data)
3. **File saved to Downloads**

---

## 🎯 Complete Access Checklist

- [ ] **Workspace URL** - Know your workspace: `https://YOUR-WORKSPACE.cloud.databricks.com/`
- [ ] **SQL Editor** - Can access: `https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor`
- [ ] **API Token Generated** - Stored securely in `.env`
- [ ] **Schema Created** - `agriculture_db` exists
- [ ] **4 Tables Created** - plants, sensor_data, plant_analysis_results, alerts
- [ ] **Foreign Keys Set** - All plant_id columns linked
- [ ] **Sample Query Works** - Can run `SELECT * FROM agriculture_db.plants;`
- [ ] **Join Query Works** - Can run multi-table queries
- [ ] **Results Download Works** - Can export query results
- [ ] **Dashboard Created** - At least one dashboard visible

---

## 🚨 Troubleshooting Connection Issues

### **Issue: Can't Connect to Databricks**

**Check:**
1. Is your workspace URL correct? (shown in browser)
2. Is your API token valid? (try generating new one)
3. Is `.env` file in `backend/` directory?
4. Did you set `USE_DATABRICKS=true`?

**Solution:**
```python
# Test connection in Python
from sqlalchemy import create_engine

engine = create_engine(
    f"postgresql://token:{token}@{host}:443/agriculture_db?sslmode=require"
)

# Try this
with engine.connect() as conn:
    result = conn.execute("SELECT 1")
    print(result)  # Should print: 1
```

### **Issue: Tables Not Showing**

**Check:**
1. Are you in correct schema? `USE agriculture_db;`
2. Did table creation complete? (check for error messages)
3. Are you in correct catalog? (should be `main`)

**Solution:**
```sql
-- Verify schema exists
SHOW DATABASES;

-- Verify tables exist
SELECT * FROM agriculture_db.information_schema.tables;

-- Verify permissions
SHOW GRANTS IN SCHEMA agriculture_db;
```

---

## 📞 Support Links

| Resource | URL |
|----------|-----|
| **Databricks Docs** | https://docs.databricks.com |
| **SQL Reference** | https://docs.databricks.com/sql/language-manual/ |
| **API Tokens** | https://docs.databricks.com/en/dev-tools/auth.html |
| **Workspace Settings** | https://docs.databricks.com/en/admin/index.html |
| **Community Support** | https://community.databricks.com |

---

## ✅ Verification Template

Save this and fill it in:

```
YOUR DATABRICKS SETUP
═════════════════════

Workspace URL (without trailing slash):
___________________________________

Workspace Name:
___________________________________

API Token (keep secret!):
dapi_****ONLY_LAST_4_CHARS****

Schema Name:
agriculture_db

Tables Created:
☐ plants
☐ sensor_data
☐ plant_analysis_results
☐ alerts

Test Query (copy & paste in SQL Editor):
SELECT COUNT(*) as plant_count FROM agriculture_db.plants;

Expected Result: plant_count = [your number]

Database User Role:
__ Owner
__ Editor
__ Viewer

Connection Status:
☐ Connected via API
☐ Connected via Web UI
☐ All tables accessible
☐ Foreign keys working
```

---

## 🎓 Learning Resources

### **Databricks SQL Tutorial**
```
1. Go to: https://YOUR-WORKSPACE.cloud.databricks.com/sql/editor
2. Copy & run these queries in order:
   - SELECT * FROM agriculture_db.plants LIMIT 10;
   - SELECT COUNT(*) FROM agriculture_db.sensor_data;
   - SELECT * FROM agriculture_db.plant_analysis_results LIMIT 1;
3. Experiment with different queries
4. Read results carefully
5. Learn from errors
```

### **SQL Basics (if needed)**
- SELECT, WHERE, JOIN, GROUP BY, ORDER BY
- See: https://docs.databricks.com/sql/language-manual/sql-ref-syntax-dml-select.html

---

**Your database is now fully connected and accessible!** 🎉

Keep your workspace URL and API token safe for future reference.

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

# Page configuration
st.set_page_config(
    page_title="Smart Agriculture Monitoring",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styling
st.markdown("""
    <style>
    .main {
        padding: 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

API_BASE = "http://localhost:8000"

# Header
st.title("🌱 Smart Agriculture Monitoring System")
st.markdown("Real-time plant health monitoring with ML-based disease detection")

# Sidebar
with st.sidebar:
    st.header("Navigation")
    page = st.selectbox(
        "Select Page",
        ["Dashboard", "Plants", "Analysis", "Alerts", "Settings"]
    )
    
    st.divider()
    
    st.header("Quick Settings")
    auto_refresh = st.checkbox("Auto Refresh", value=True)
    refresh_interval = st.slider("Refresh Interval (seconds)", 5, 60, 15)

# Functions
@st.cache_data(ttl=30)
def fetch_plants():
    try:
        response = requests.get(f"{API_BASE}/api/plants")
        return response.json()
    except Exception as e:
        st.error(f"Error fetching plants: {str(e)}")
        return []

@st.cache_data(ttl=30)
def fetch_alerts():
    try:
        response = requests.get(f"{API_BASE}/api/alerts")
        return response.json()
    except Exception as e:
        st.error(f"Error fetching alerts: {str(e)}")
        return []

@st.cache_data(ttl=30)
def fetch_alert_stats():
    try:
        response = requests.get(f"{API_BASE}/api/alerts/summary/stats")
        return response.json()
    except Exception as e:
        st.error(f"Error fetching alert stats: {str(e)}")
        return {}

# Dashboard Page
if page == "Dashboard":
    st.header("Dashboard Overview")
    
    plants = fetch_plants()
    alert_stats = fetch_alert_stats()
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Plants", len(plants), "+1")
    
    with col2:
        healthy = sum(1 for p in plants if p.get("current_health_status") == "healthy")
        st.metric("Healthy Plants", healthy, f"+{healthy}")
    
    with col3:
        dehydrated = sum(1 for p in plants if p.get("current_health_status") == "dehydrated")
        st.metric("Dehydrated Plants", dehydrated)
    
    with col4:
        diseased = sum(1 for p in plants if p.get("current_health_status") == "diseased")
        st.metric("Diseased Plants", diseased)
    
    st.divider()
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Plant Health Status Distribution")
        
        health_data = {
            "Healthy": sum(1 for p in plants if p.get("current_health_status") == "healthy"),
            "Dehydrated": sum(1 for p in plants if p.get("current_health_status") == "dehydrated"),
            "Diseased": sum(1 for p in plants if p.get("current_health_status") == "diseased")
        }
        
        if sum(health_data.values()) > 0:
            fig = px.pie(
                values=list(health_data.values()),
                names=list(health_data.keys()),
                colors=["#2ecc71", "#f39c12", "#e74c3c"],
                hole=35
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No plants registered yet.")
    
    with col2:
        st.subheader("Alert Summary")
        
        alert_data = alert_stats.get("alert_types", {})
        if alert_data:
            fig = px.bar(
                x=list(alert_data.keys()),
                y=list(alert_data.values()),
                labels={"x": "Alert Type", "y": "Count"},
                color=list(alert_data.keys()),
                color_discrete_sequence=["#e74c3c", "#f39c12", "#3498db"]
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No alerts generated yet.")
    
    st.divider()
    
    # Recent Alerts
    st.subheader("Recent Alerts")
    alerts = fetch_alerts()
    
    if alerts:
        df_alerts = pd.DataFrame(alerts[:10])
        st.dataframe(
            df_alerts[["id", "plant_id", "title", "severity", "is_resolved"]],
            use_container_width=True
        )
    else:
        st.success("No alerts at the moment.")

# Plants Page
elif page == "Plants":
    st.header("Manage Plants")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("🔄 Refresh"):
            st.cache_data.clear()
    
    plants = fetch_plants()
    
    if plants:
        # Display plants as a table
        df_plants = pd.DataFrame(plants)
        st.dataframe(
            df_plants[["id", "name", "species", "location", "current_health_status"]],
            use_container_width=True
        )
        
        # Plant details
        st.subheader("Select Plant for Details")
        plant_names = {p["id"]: f"{p['name']} ({p['species']})" for p in plants}
        selected_plant_id = st.selectbox("Plant", options=list(plant_names.keys()), format_func=lambda x: plant_names[x])
        
        if selected_plant_id:
            plant = next(p for p in plants if p["id"] == selected_plant_id)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Species", plant.get("species", "N/A"))
            with col2:
                st.metric("Location", plant.get("location", "N/A"))
            with col3:
                st.metric("Status", plant.get("current_health_status", "Unknown").upper())
    else:
        st.info("No plants registered yet. Add a plant using the API or admin panel.")
    
    # Add new plant form
    st.divider()
    st.subheader("Add New Plant")
    
    with st.form("add_plant_form"):
        name = st.text_input("Plant Name")
        species = st.text_input("Species")
        variety = st.text_input("Variety (optional)")
        location = st.text_input("Location")
        soil_type = st.selectbox("Soil Type", ["Loamy", "Sandy", "Clay", "Other"])
        
        if st.form_submit_button("Add Plant"):
            try:
                plant_data = {
                    "name": name,
                    "species": species,
                    "variety": variety,
                    "location": location,
                    "soil_type": soil_type
                }
                response = requests.post(f"{API_BASE}/api/plants", json=plant_data)
                if response.status_code == 200:
                    st.success("Plant added successfully!")
                    st.cache_data.clear()
                else:
                    st.error("Failed to add plant")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Analysis Page
elif page == "Analysis":
    st.header("Plant Analysis")
    
    plants = fetch_plants()
    
    if not plants:
        st.info("No plants available for analysis. Add plants first.")
    else:
        plant_names = {p["id"]: f"{p['name']} ({p['species']})" for p in plants}
        selected_plant_id = st.selectbox("Select Plant", options=list(plant_names.keys()), format_func=lambda x: plant_names[x])
        
        st.subheader("Sensor Data Analysis")
        
        with st.form("sensor_analysis_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                moisture = st.slider("Soil Moisture (%)", 0, 100, 65)
                temperature = st.slider("Temperature (°C)", -20, 50, 25)
                humidity = st.slider("Humidity (%)", 0, 100, 55)
            
            with col2:
                ph = st.slider("Soil pH", 0.0, 14.0, 6.5)
                light = st.number_input("Light Intensity (lux)", 0, 5000, 1500)
                nitrogen = st.number_input("Nitrogen (ppm)", 0, 500, 250)
            
            if st.form_submit_button("Analyze Sensors"):
                try:
                    sensor_data = {
                        "plant_id": selected_plant_id,
                        "moisture": moisture,
                        "temperature": temperature,
                        "humidity": humidity,
                        "ph": ph,
                        "light_intensity": light,
                        "nitrogen": nitrogen,
                        "phosphorus": None,
                        "potassium": None
                    }
                    
                    response = requests.post(
                        f"{API_BASE}/api/analyze/sensors",
                        json=sensor_data
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.success("Analysis Complete!")
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Health Score", f"{result['health_score']:.1f}/100")
                        with col2:
                            st.metric("Status", result['health_status'].upper())
                        with col3:
                            st.metric("Overall Status", result['status'].upper())
                        
                        # Detailed analysis
                        st.subheader("Detailed Analysis")
                        
                        analysis = result.get("analysis_details", {})
                        for sensor_key, sensor_info in analysis.items():
                            if isinstance(sensor_info, dict) and "score" in sensor_info:
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.metric(
                                        sensor_key.upper(),
                                        f"{sensor_info['value']:.1f} {sensor_info.get('unit', '')}",
                                        f"Score: {sensor_info['score']:.1f}"
                                    )
                                with col2:
                                    st.write(f"Status: **{sensor_info.get('status', 'Unknown').upper()}**")
                        
                        # Recommendations
                        st.subheader("Recommendations")
                        recommendations = result.get("recommendations", [])
                        for rec in recommendations:
                            st.write(f"• {rec}")
                    else:
                        st.error(f"Analysis failed: {response.text}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Alerts Page
elif page == "Alerts":
    st.header("System Alerts")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("🔄 Refresh"):
            st.cache_data.clear()
    
    alerts = fetch_alerts()
    alert_stats = fetch_alert_stats()
    
    # Alert summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Alerts", alert_stats.get("total_alerts", 0))
    with col2:
        st.metric("Unresolved", alert_stats.get("unresolved_alerts", 0))
    with col3:
        st.metric("Critical", alert_stats.get("critical_alerts", 0))
    with col4:
        st.metric("High Priority", alert_stats.get("high_alerts", 0))
    
    st.divider()
    
    # Filter alerts
    col1, col2, col3 = st.columns(3)
    
    with col1:
        severity_filter = st.selectbox("Filter by Severity", ["All", "critical", "high", "medium", "low"])
    
    with col2:
        status_filter = st.selectbox("Filter by Status", ["All", "Unresolved", "Resolved"])
    
    # Display alerts
    if alerts:
        filtered_alerts = alerts
        
        if severity_filter != "All":
            filtered_alerts = [a for a in filtered_alerts if a.get("severity") == severity_filter]
        
        if status_filter == "Unresolved":
            filtered_alerts = [a for a in filtered_alerts if not a.get("is_resolved")]
        elif status_filter == "Resolved":
            filtered_alerts = [a for a in filtered_alerts if a.get("is_resolved")]
        
        st.dataframe(
            pd.DataFrame(filtered_alerts)[["id", "plant_id", "title", "severity", "is_resolved"]],
            use_container_width=True
        )
    else:
        st.success("No alerts at the moment.")

# Settings Page
elif page == "Settings":
    st.header("System Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Database Settings")
        st.write("Coming soon...")
    
    with col2:
        st.subheader("Notification Settings")
        st.write("Coming soon...")
    
    st.divider()
    
    st.subheader("API Configuration")
    st.write(f"API Base URL: `{API_BASE}`")
    
    # Test connection
    if st.button("Test API Connection"):
        try:
            response = requests.get(f"{API_BASE}/health")
            if response.status_code == 200:
                st.success("✅ API Connection Successful!")
                st.json(response.json())
            else:
                st.error(f"❌ API Error: {response.status_code}")
        except Exception as e:
            st.error(f"❌ Connection Failed: {str(e)}")

# Footer
st.divider()
st.markdown("""
    <small style='color: #999;'>
    Smart Agriculture Monitoring System | v1.0.0 | 
    <a href='#'>Documentation</a> | 
    <a href='#'>Report Issue</a>
    </small>
""", unsafe_allow_html=True)

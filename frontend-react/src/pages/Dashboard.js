import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './Dashboard.css';

function Dashboard({ plants, loading, onRefresh, apiBase }) {
  const [stats, setStats] = useState({
    total_plants: 0,
    healthy: 0,
    dehydrated: 0,
    diseased: 0
  });
  const [alerts, setAlerts] = useState([]);
  const [plantAnalysis, setPlantAnalysis] = useState({});
  const [generatingData, setGeneratingData] = useState(false);
  const [dataSource, setDataSource] = useState("mock"); // Track current data source
  const [apiKeyInput, setApiKeyInput] = useState("");
  const [showApiKeyModal, setShowApiKeyModal] = useState(false);
  const [aiProvider, setAiProvider] = useState("gemini");
  const [showAiModal, setShowAiModal] = useState(false);
  const [aiAnalysisResults, setAiAnalysisResults] = useState({});
  const [aiLoading, setAiLoading] = useState(false);
  const [sensorData, setSensorData] = useState([]);
  const [loadingSensorData, setLoadingSensorData] = useState(false);

  useEffect(() => {
    calculateStats();
    fetchAlerts();
    fetchSensorData();
  }, [plants]);

  const calculateStats = () => {
    const newStats = {
      total_plants: plants.length,
      healthy: plants.filter(p => p.current_health_status === 'healthy').length,
      dehydrated: plants.filter(p => p.current_health_status === 'dehydrated').length,
      diseased: plants.filter(p => p.current_health_status === 'diseased').length
    };
    setStats(newStats);
  };

  const fetchAlerts = async () => {
    try {
      const response = await axios.get(`${apiBase}/api/alerts`);
      setAlerts(response.data.slice(0, 5)); // Get last 5 alerts
    } catch (error) {
      console.error('Failed to fetch alerts:', error);
    }
  };

  const fetchSensorData = async () => {
    setLoadingSensorData(true);
    try {
      const response = await axios.get(`${apiBase}/api/sensor-data?limit=20`);
      setSensorData(response.data);
    } catch (error) {
      console.error('Failed to fetch sensor data:', error);
    } finally {
      setLoadingSensorData(false);
    }
  };

  const generateMockData = async () => {
    setGeneratingData(true);
    try {
      const response = await axios.post(`${apiBase}/api/plants/mock/generate`, {}, { params: { count: 5 } });
      
      // Extract plant data and analysis
      const analysis = {};
      response.data.plants.forEach(item => {
        analysis[item.plant.id] = item.health_analysis;
      });
      
      setPlantAnalysis(analysis);
      setDataSource("mock");
      
      // Fetch updated plants list
      const plantsResponse = await axios.get(`${apiBase}/api/plants`);
      onRefresh();
      
    } catch (error) {
      console.error('Failed to generate mock data:', error);
      alert('Failed to generate mock data. Make sure the backend is running on ' + apiBase);
    } finally {
      setGeneratingData(false);
    }
  };

  const generateRealData = async () => {
    setGeneratingData(true);
    try {
      const params = {};
      if (apiKeyInput.trim()) {
        params.api_key = apiKeyInput;
      }
      
      const response = await axios.post(`${apiBase}/api/plants/real/generate`, {}, { params });
      
      // Extract plant data and analysis
      const analysis = {};
      response.data.plants.forEach(item => {
        analysis[item.plant.id] = item.health_analysis;
      });
      
      setPlantAnalysis(analysis);
      setDataSource("real");
      setShowApiKeyModal(false);
      
      // Fetch updated plants list
      const plantsResponse = await axios.get(`${apiBase}/api/plants`);
      onRefresh();
      
      // Show message about API usage
      if (response.data.note) {
        alert(response.data.note);
      }
      
    } catch (error) {
      console.error('Failed to generate real data:', error);
      alert('Failed to generate real data. ' + (error.response?.data?.detail || error.message));
    } finally {
      setGeneratingData(false);
    }
  };

  const refreshMockData = async () => {
    setGeneratingData(true);
    try {
      const response = await axios.post(`${apiBase}/api/plants/mock/refresh`);
      
      // Update analysis
      const analysis = {};
      response.data.plants.forEach(item => {
        analysis[item.plant.id] = item.health_analysis;
      });
      
      setPlantAnalysis(analysis);
      onRefresh();
      
    } catch (error) {
      console.error('Failed to refresh data:', error);
      alert('Please generate mock data first.');
    } finally {
      setGeneratingData(false);
    }
  };

  const refreshRealData = async () => {
    setGeneratingData(true);
    try {
      const params = {};
      if (apiKeyInput.trim()) {
        params.api_key = apiKeyInput;
      }
      
      const response = await axios.post(`${apiBase}/api/plants/real/refresh`, {}, { params });
      
      // Update analysis
      const analysis = {};
      response.data.plants.forEach(item => {
        analysis[item.plant.id] = item.health_analysis;
      });
      
      setPlantAnalysis(analysis);
      onRefresh();
      
    } catch (error) {
      console.error('Failed to refresh real data:', error);
      alert('Failed to refresh real data. Make sure you have plants loaded: ' + error.message);
    } finally {
      setGeneratingData(false);
    }
  };

  const analyzeWithAI = async () => {
    if (!apiKeyInput.trim()) {
      alert('Please enter your API key');
      return;
    }

    setAiLoading(true);
    try {
      const response = await axios.post(`${apiBase}/api/plants/ai/analyze-all`, {}, {
        params: {
          provider: aiProvider,
          api_key: apiKeyInput
        }
      });

      // Store AI analysis results
      const results = {};
      response.data.results.forEach(item => {
        results[item.plant_id] = item;
      });
      setAiAnalysisResults(results);
      setShowAiModal(false);

      alert(`AI Analysis complete! Analyzed ${response.data.results.length} plants with ${aiProvider}`);
    } catch (error) {
      console.error('Failed to analyze with AI:', error);
      alert('Failed to analyze plants: ' + (error.response?.data?.detail || error.message));
    } finally {
      setAiLoading(false);
    }
  };

  if (loading) {
    return <div className="loading"><div className="spinner"></div>Loading...</div>;
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>Dashboard</h2>
        <div className="header-buttons">
          <button 
            className="btn-primary" 
            onClick={onRefresh}
            disabled={generatingData}
          >
            Refresh Data
          </button>
          <button 
            className="btn-secondary" 
            onClick={generateMockData}
            disabled={generatingData}
          >
            {generatingData ? 'Generating...' : '📊 Mock Data'}
          </button>
          <button 
            className="btn-secondary" 
            onClick={() => setShowApiKeyModal(true)}
            disabled={generatingData}
          >
            {generatingData ? 'Generating...' : '🌍 Real API Data'}
          </button>
          <button 
            className="btn-secondary" 
            onClick={() => setShowAiModal(true)}
            disabled={aiLoading || plants.length === 0}
          >
            {aiLoading ? 'Analyzing...' : '🤖 AI Analysis'}
          </button>
          {plants.length > 0 && (
            <button 
              className="btn-secondary" 
              onClick={dataSource === "real" ? refreshRealData : refreshMockData}
              disabled={generatingData}
            >
              {generatingData ? 'Refreshing...' : '🔄 Refresh'}
            </button>
          )}
        </div>
      </div>

      {/* API Key Modal */}
      {showApiKeyModal && (
        <div className="modal-overlay" onClick={() => setShowApiKeyModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h3>Load Real API Data (OpenWeatherMap)</h3>
            <p>Using free tier without API key. For better accuracy, add your free API key:</p>
            <input
              type="text"
              placeholder="Enter your OpenWeatherMap API Key (optional)"
              value={apiKeyInput}
              onChange={(e) => setApiKeyInput(e.target.value)}
              className="api-key-input"
            />
            <p className="api-info">
              Get free API key at: <a href="https://openweathermap.org/api" target="_blank" rel="noopener noreferrer">
                https://openweathermap.org/api
              </a>
            </p>
            <div className="modal-buttons">
              <button 
                className="btn-primary"
                onClick={generateRealData}
                disabled={generatingData}
              >
                {generatingData ? 'Loading...' : 'Load Real Data'}
              </button>
              <button 
                className="btn-secondary"
                onClick={() => setShowApiKeyModal(false)}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* AI Analysis Modal */}
      {showAiModal && (
        <div className="modal-overlay" onClick={() => setShowAiModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h3>🤖 AI Plant Analysis</h3>
            <p>Get AI-powered insights using Google Gemini or Groq</p>
            
            <div className="ai-provider-selector">
              <label>
                <input
                  type="radio"
                  name="ai-provider"
                  value="gemini"
                  checked={aiProvider === "gemini"}
                  onChange={(e) => setAiProvider(e.target.value)}
                />
                <span className="provider-label">
                  Google Gemini
                  <small>Get free key: https://ai.google.dev/</small>
                </span>
              </label>
              <label>
                <input
                  type="radio"
                  name="ai-provider"
                  value="groq"
                  checked={aiProvider === "groq"}
                  onChange={(e) => setAiProvider(e.target.value)}
                />
                <span className="provider-label">
                  Groq
                  <small>Get free key: https://console.groq.com/</small>
                </span>
              </label>
            </div>
            
            <input
              type="password"
              placeholder="Enter your API Key"
              value={apiKeyInput}
              onChange={(e) => setApiKeyInput(e.target.value)}
              className="api-key-input"
            />
            <p className="api-info">
              <strong>Features:</strong>
              <ul>
                <li>Intelligent health analysis based on sensor data</li>
                <li>Specific care recommendations</li>
                <li>Disease/deficiency detection</li>
                <li>Optimal parameter ranges</li>
              </ul>
            </p>
            <div className="modal-buttons">
              <button 
                className="btn-primary"
                onClick={analyzeWithAI}
                disabled={aiLoading || !apiKeyInput.trim()}
              >
                {aiLoading ? 'Analyzing...' : 'Analyze All Plants'}
              </button>
              <button 
                className="btn-secondary"
                onClick={() => setShowAiModal(false)}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Plants</h3>
          <p className="stat-value">{stats.total_plants}</p>
          <p className="stat-label">Under Monitoring</p>
        </div>

        <div className="stat-card healthy">
          <h3>Healthy</h3>
          <p className="stat-value text-success">{stats.healthy}</p>
          <p className="stat-label">Plants</p>
        </div>

        <div className="stat-card warning">
          <h3>Dehydrated</h3>
          <p className="stat-value text-warning">{stats.dehydrated}</p>
          <p className="stat-label">Plants</p>
        </div>

        <div className="stat-card danger">
          <h3>Diseased</h3>
          <p className="stat-value text-danger">{stats.diseased}</p>
          <p className="stat-label">Plants</p>
        </div>
      </div>

      {/* Recent Alerts */}
      <div className="card">
        <div className="card-header">
          Recent Alerts ({alerts.length})
        </div>

        {alerts.length === 0 ? (
          <p style={{ padding: '20px', color: '#7f8c8d' }}>No alerts at the moment. Keep monitoring!</p>
        ) : (
          <div className="alerts-list">
            {alerts.map((alert, index) => (
              <div key={index} className={`alert-item severity-${alert.severity}`}>
                <div className="alert-content">
                  <h4>{alert.title}</h4>
                  <p>{alert.description}</p>
                  <small>Plant ID: {alert.plant_id}</small>
                </div>
                <div className="alert-severity">
                  {alert.severity?.toUpperCase()}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent Sensor Data */}
      <div className="card">
        <div className="card-header">
          Recent Sensor Data ({sensorData.length})
          <button 
            className="btn-small" 
            onClick={fetchSensorData}
            disabled={loadingSensorData}
          >
            {loadingSensorData ? 'Loading...' : '🔄 Refresh'}
          </button>
        </div>

        {sensorData.length === 0 ? (
          <p style={{ padding: '20px', color: '#7f8c8d' }}>No sensor data available. Add some plants and sensor readings!</p>
        ) : (
          <div className="sensor-data-table">
            <table>
              <thead>
                <tr>
                  <th>Plant ID</th>
                  <th>Source</th>
                  <th>Temperature (°C)</th>
                  <th>Humidity (%)</th>
                  <th>Soil Moisture (%)</th>
                  <th>Disease Info</th>
                  <th>Analysis</th>
                  <th>Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {sensorData.map((data, index) => (
                  <tr key={data.id || index}>
                    <td>{data.plant_id}</td>
                    <td>
                      <span className={`source-badge ${data.input_source.toLowerCase()}`}>
                        {data.input_source}
                      </span>
                    </td>
                    <td>{data.temperature}°C</td>
                    <td>{data.humidity}%</td>
                    <td>{data.soil_moisture}%</td>
                    <td>{data.disease_info || '-'}</td>
                    <td>
                      <span className={`health-badge ${data.disease_info ? 'diseased' : 'healthy'}`}>
                        {data.disease_info ? 'Needs Attention' : 'Healthy'}
                      </span>
                    </td>
                    <td>{new Date(data.created_on).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Health Analysis Details */}
      {Object.keys(plantAnalysis).length > 0 && (
        <div className="card">
          <div className="card-header">Plant Health Analysis</div>
          <div className="analysis-grid">
            {plants.map(plant => {
              const analysis = plantAnalysis[plant.id];
              if (!analysis) return null;
              
              return (
                <div key={plant.id} className="analysis-card">
                  <h4>{plant.name}</h4>
                  <div className="analysis-header">
                    <span className={`health-badge ${analysis.health_status}`}>
                      {analysis.health_status.toUpperCase()}
                    </span>
                    <span className="health-score">{analysis.health_score}/100</span>
                  </div>
                  
                  <div className="metrics">
                    <h5>Key Metrics:</h5>
                    <div className="metric-row">
                      <span>💧 Moisture:</span>
                      <strong>{analysis.metrics.moisture}%</strong>
                    </div>
                    <div className="metric-row">
                      <span>🌡️ Temperature:</span>
                      <strong>{analysis.metrics.temperature}°C</strong>
                    </div>
                    <div className="metric-row">
                      <span>💨 Humidity:</span>
                      <strong>{analysis.metrics.humidity}%</strong>
                    </div>
                    <div className="metric-row">
                      <span>⚗️ pH:</span>
                      <strong>{analysis.metrics.ph}</strong>
                    </div>
                    <div className="metric-row">
                      <span>☀️ Light:</span>
                      <strong>{analysis.metrics.light_intensity} lux</strong>
                    </div>
                  </div>
                  
                  {analysis.issues.length > 0 && (
                    <div className="issues">
                      <h5>⚠️ Issues:</h5>
                      <ul>
                        {analysis.issues.map((issue, idx) => (
                          <li key={idx}>{issue}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  
                  <div className="recommendation">
                    <p><strong>💡 Recommendation:</strong> {analysis.recommendation}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* AI Analysis Results */}
      {Object.keys(aiAnalysisResults).length > 0 && (
        <div className="card">
          <div className="card-header">🤖 AI-Powered Analysis Results</div>
          <div className="analysis-grid">
            {plants.map(plant => {
              const aiResult = aiAnalysisResults[plant.id];
              if (!aiResult) return null;
              
              return (
                <div key={plant.id} className="ai-analysis-card">
                  <h4>{aiResult.plant_name}</h4>
                  <div className="ai-provider-badge">
                    {aiResult.ai_provider}
                  </div>
                  
                  <div className="analysis-header">
                    <span className={`health-badge ${aiResult.health_status}`}>
                      {aiResult.health_status.toUpperCase()}
                    </span>
                    <span className="health-score">{aiResult.health_score}/100</span>
                  </div>
                  
                  <div className="ai-analysis-text">
                    <p>{aiResult.ai_analysis}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Quick Stats */}
      <div className="card">
        <div className="card-header">Plant Health Overview</div>
        <div style={{ padding: '20px' }}>
          {plants.length === 0 ? (
            <p style={{ color: '#7f8c8d' }}>No plants to display. Click "Generate Mock Data" to start monitoring.</p>
          ) : (
            <div>
              <div style={{ marginBottom: '15px' }}>
                <strong>Health Status Distribution:</strong>
                <div style={{ marginTop: '10px', fontSize: '14px' }}>
                  <p>🟢 Healthy: {((stats.healthy / stats.total_plants) * 100 || 0).toFixed(1)}%</p>
                  <p>🟡 Dehydrated: {((stats.dehydrated / stats.total_plants) * 100 || 0).toFixed(1)}%</p>
                  <p>🔴 Diseased: {((stats.diseased / stats.total_plants) * 100 || 0).toFixed(1)}%</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;

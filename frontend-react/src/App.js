import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';
import Header from './components/Header';
import PlantsList from './components/PlantsList';
import Dashboard from './pages/Dashboard';

const API_BASE = 'http://localhost:8000';

function App() {
  const [plants, setPlants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [currentPage, setCurrentPage] = useState('dashboard');

  useEffect(() => {
    fetchPlants();
  }, []);

  const fetchPlants = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE}/api/plants`);
      setPlants(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch plants: ' + err.message);
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddPlant = async (plantData) => {
    try {
      const response = await axios.post(`${API_BASE}/api/plants`, plantData);
      setPlants([...plants, response.data]);
    } catch (err) {
      setError('Failed to add plant: ' + err.message);
    }
  };

  return (
    <div className="App">
      <Header 
        currentPage={currentPage} 
        onPageChange={setCurrentPage}
      />
      
      <main className="main-content">
        {error && <div className="alert alert-danger">{error}</div>}
        
        {currentPage === 'dashboard' && (
          <Dashboard 
            plants={plants} 
            loading={loading}
            onRefresh={fetchPlants}
            apiBase={API_BASE}
          />
        )}
        
        {currentPage === 'plants' && (
          <PlantsList 
            plants={plants}
            loading={loading}
            onAddPlant={handleAddPlant}
            onRefresh={fetchPlants}
            apiBase={API_BASE}
          />
        )}
      </main>
    </div>
  );
}

export default App;

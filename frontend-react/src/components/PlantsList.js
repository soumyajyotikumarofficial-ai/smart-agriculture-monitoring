import React, { useState } from 'react';
import PlantCard from './PlantCard';
import './PlantsList.css';

function PlantsList({ plants, loading, onAddPlant, apiBase }) {
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    plant_id: '',
    plant_name: ''
  });

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onAddPlant(formData);
    setFormData({ plant_id: '', plant_name: '' });
    setShowForm(false);
  };

  if (loading) {
    return <div className="loading">Loading plants...</div>;
  }

  return (
    <div className="plants-list-container">
      <div className="plants-header">
        <h2>Monitored Plants</h2>
        <button 
          className="btn-primary"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? 'Cancel' : '+ Add New Plant'}
        </button>
      </div>

      {showForm && (
        <form className="plant-form card" onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Plant ID *</label>
            <input 
              type="text"
              name="plant_id"
              value={formData.plant_id}
              onChange={handleInputChange}
              placeholder="e.g., tomato_001"
              required
            />
          </div>

          <div className="form-group">
            <label>Plant Name</label>
            <input 
              type="text"
              name="plant_name"
              value={formData.plant_name}
              onChange={handleInputChange}
              placeholder="e.g., Cherry Tomato"
            />
          </div>

          <button type="submit" className="btn-primary">Add Plant</button>
        </form>
      )}

      {plants.length === 0 ? (
        <div className="no-plants">
          <p>No plants registered yet. Add your first plant to start monitoring!</p>
        </div>
      ) : (
        <div className="grid">
          {plants.map(plant => (
            <PlantCard 
              key={plant.id} 
              plant={plant}
              onAnalyze={() => console.log('Analyzing plant:', plant.id)}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export default PlantsList;

import React, { useState } from 'react';
import PlantCard from './PlantCard';
import './PlantsList.css';

function PlantsList({ plants, loading, onAddPlant, apiBase }) {
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    species: '',
    variety: '',
    location: '',
    soil_type: ''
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
    setFormData({ name: '', species: '', variety: '', location: '', soil_type: '' });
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
            <label>Plant Name *</label>
            <input 
              type="text"
              name="name"
              value={formData.name}
              onChange={handleInputChange}
              required
            />
          </div>

          <div className="form-group">
            <label>Species *</label>
            <input 
              type="text"
              name="species"
              value={formData.species}
              onChange={handleInputChange}
              required
            />
          </div>

          <div className="form-group">
            <label>Variety</label>
            <input 
              type="text"
              name="variety"
              value={formData.variety}
              onChange={handleInputChange}
            />
          </div>

          <div className="form-group">
            <label>Location *</label>
            <input 
              type="text"
              name="location"
              value={formData.location}
              onChange={handleInputChange}
              required
            />
          </div>

          <div className="form-group">
            <label>Soil Type</label>
            <input 
              type="text"
              name="soil_type"
              value={formData.soil_type}
              onChange={handleInputChange}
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

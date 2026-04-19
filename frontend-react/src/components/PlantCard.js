import React from 'react';
import './PlantCard.css';

function PlantCard({ plant, onAnalyze }) {
  return (
    <div className="plant-card">
      <div className="plant-header">
        <h3>{plant.plant_name || plant.plant_id}</h3>
        <span className="plant-id">ID: {plant.plant_id}</span>
      </div>
      
      <div className="plant-details">
        {plant.plant_name && <p><strong>Name:</strong> {plant.plant_name}</p>}
        <p><strong>Created:</strong> {new Date(plant.created_on).toLocaleDateString()}</p>
        {plant.updated_on && <p><strong>Updated:</strong> {new Date(plant.updated_on).toLocaleDateString()}</p>}
      </div>

      <div className="plant-actions">
        <button className="btn-secondary" onClick={() => onAnalyze(plant.plant_id)}>
          Analyze
        </button>
        <button className="btn-secondary">
          View Sensor Data
        </button>
      </div>
    </div>
  );
}

export default PlantCard;

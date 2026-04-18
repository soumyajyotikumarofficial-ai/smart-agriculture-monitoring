import React from 'react';
import './PlantCard.css';

function PlantCard({ plant, onAnalyze }) {
  const getHealthColor = (status) => {
    switch(status) {
      case 'healthy': return '#2ecc71';
      case 'dehydrated': return '#f39c12';
      case 'diseased': return '#e74c3c';
      default: return '#95a5a6';
    }
  };

  return (
    <div className="plant-card">
      <div className="plant-header">
        <h3>{plant.name}</h3>
        <span 
          className={`health-badge ${plant.current_health_status}`}
          style={{ backgroundColor: getHealthColor(plant.current_health_status) }}
        >
          {plant.current_health_status.toUpperCase()}
        </span>
      </div>
      
      <div className="plant-details">
        <p><strong>Species:</strong> {plant.species}</p>
        {plant.variety && <p><strong>Variety:</strong> {plant.variety}</p>}
        <p><strong>Location:</strong> {plant.location}</p>
        {plant.soil_type && <p><strong>Soil Type:</strong> {plant.soil_type}</p>}
      </div>

      <div className="plant-actions">
        <button className="btn-secondary" onClick={() => onAnalyze(plant.id)}>
          Analyze
        </button>
        <button className="btn-secondary">
          View Details
        </button>
      </div>
    </div>
  );
}

export default PlantCard;

import React from 'react';
import './Header.css';

function Header({ currentPage, onPageChange }) {
  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <h1 className="logo">🌱 SmartAgri Monitor</h1>
          
          <nav className="nav">
            <button 
              className={`nav-link ${currentPage === 'dashboard' ? 'active' : ''}`}
              onClick={() => onPageChange('dashboard')}
            >
              Dashboard
            </button>
            <button 
              className={`nav-link ${currentPage === 'plants' ? 'active' : ''}`}
              onClick={() => onPageChange('plants')}
            >
              Plants
            </button>
          </nav>

          <div className="header-info">
            <span className="status-badge online">● Online</span>
          </div>
        </div>
      </div>
    </header>
  );
}

export default Header;

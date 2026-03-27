import React from 'react';
import { useLocation } from 'react-router-dom';
import { FiMenu, FiSun, FiMoon } from 'react-icons/fi';
import { useTheme } from '../hooks/useTheme';
import './Header.css';

const pageTitles = {
  '/dashboard': 'Dashboard',
  '/scan': 'Scan Plant',
  '/compounds': 'Compound Database',
  '/history': 'Prediction History',
  '/profile': 'Profile Settings',
};

function Header({ onMenuClick }) {
  const location = useLocation();
  const [theme, toggleTheme] = useTheme();

  const title = Object.entries(pageTitles).find(([path]) =>
    location.pathname.startsWith(path)
  )?.[1] || 'PlantGuard AI';

  return (
    <header className="header">
      <button className="header-menu" onClick={onMenuClick}>
        <FiMenu />
      </button>
      <h1 className="header-title">{title}</h1>
      <div className="header-actions">
        <button className="header-theme" onClick={toggleTheme} title="Toggle theme">
          {theme === 'dark' ? <FiSun /> : <FiMoon />}
        </button>
      </div>
    </header>
  );
}

export default Header;

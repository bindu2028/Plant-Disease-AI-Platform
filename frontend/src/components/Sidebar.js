import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import {
  FiGrid, FiCamera, FiClock, FiUser, FiLogOut, FiX, FiDroplet, FiBookOpen
} from 'react-icons/fi';
import { useAuth } from '../context/AuthContext';
import './Sidebar.css';

const navItems = [
  { to: '/dashboard', icon: <FiGrid />, label: 'Dashboard' },
  { to: '/scan',      icon: <FiCamera />, label: 'Scan Plant' },
  { to: '/compounds', icon: <FiDroplet />, label: 'Compounds' },
  { to: '/treatments', icon: <FiBookOpen />, label: 'Treatments' },
  { to: '/history',   icon: <FiClock />, label: 'History' },
  { to: '/profile',   icon: <FiUser />, label: 'Profile' },
];

function Sidebar({ open, onClose }) {
  const { logout, user } = useAuth();
  const location = useLocation();

  return (
    <>
      {/* Overlay for mobile */}
      {open && <div className="sidebar-overlay" onClick={onClose} />}

      <aside className={`sidebar ${open ? 'sidebar--open' : ''}`}>
        {/* Brand */}
        <div className="sidebar-brand">
          <span className="sidebar-logo">🌿</span>
          <span className="sidebar-title">PlantGuard AI</span>
          <button className="sidebar-close" onClick={onClose}>
            <FiX />
          </button>
        </div>

        {/* Navigation */}
        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `sidebar-link ${isActive ? 'sidebar-link--active' : ''}`
              }
              onClick={onClose}
            >
              <span className="sidebar-link-icon">{item.icon}</span>
              <span className="sidebar-link-label">{item.label}</span>
            </NavLink>
          ))}
        </nav>

        {/* User info + logout */}
        <div className="sidebar-footer">
          <div className="sidebar-user">
            <div className="sidebar-avatar">
              {user?.username?.charAt(0)?.toUpperCase() || 'U'}
            </div>
            <div className="sidebar-user-info">
              <span className="sidebar-username">{user?.username || 'User'}</span>
              <span className="sidebar-email">{user?.email || ''}</span>
            </div>
          </div>
          <button className="sidebar-link sidebar-logout" onClick={logout}>
            <span className="sidebar-link-icon"><FiLogOut /></span>
            <span className="sidebar-link-label">Logout</span>
          </button>
        </div>
      </aside>
    </>
  );
}

export default Sidebar;

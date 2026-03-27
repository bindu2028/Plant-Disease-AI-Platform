import React from 'react';
import { Link } from 'react-router-dom';
import { FiHome } from 'react-icons/fi';

function NotFound() {
  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      textAlign: 'center',
      padding: '2rem',
    }}>
      <span style={{ fontSize: '4rem', marginBottom: '1rem' }}>🌿</span>
      <h1 style={{ fontSize: '5rem', fontWeight: 800, color: 'var(--color-primary)', lineHeight: 1 }}>
        404
      </h1>
      <p style={{ fontSize: '1.25rem', color: 'var(--color-text-secondary)', margin: '1rem 0 2rem' }}>
        This page doesn&apos;t exist. It may have wilted away.
      </p>
      <Link to="/" className="btn btn-primary btn-lg">
        <FiHome /> Back to Home
      </Link>
    </div>
  );
}

export default NotFound;

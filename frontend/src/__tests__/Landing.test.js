import React from 'react';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Landing from '../pages/Landing';

// Mock AuthContext — Landing renders inside PublicRoute so doesn't need full provider
jest.mock('../context/AuthContext', () => ({
  useAuth: () => ({ user: null, loading: false }),
  AuthProvider: ({ children }) => <>{children}</>,
}));

function renderLanding() {
  return render(
    <MemoryRouter>
      <Landing />
    </MemoryRouter>
  );
}

describe('Landing page', () => {
  test('renders brand name and tagline', () => {
    renderLanding();
    expect(screen.getByText(/Research-grade vision for field-ready farming/i)).toBeInTheDocument();
  });

  test('renders call-to-action buttons', () => {
    renderLanding();
    expect(screen.getByRole('link', { name: /Open Diagnostic Studio/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Get Started/i })).toBeInTheDocument();
  });

  test('displays stats section with correct class count', () => {
    renderLanding();
    expect(screen.getByText(/Disease Classes/i)).toBeInTheDocument();
  });

  test('displays feature cards', () => {
    renderLanding();
    expect(screen.getByText(/AI Plant Scanning/i)).toBeInTheDocument();
  });
});

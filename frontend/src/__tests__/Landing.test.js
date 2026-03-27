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
    expect(screen.getByText(/PlantGuard/i)).toBeInTheDocument();
  });

  test('renders call-to-action buttons', () => {
    renderLanding();
    const links = screen.getAllByRole('link');
    const texts = links.map((l) => l.textContent.toLowerCase());
    // Should have a Get Started or Sign Up link
    expect(texts.some((t) => t.includes('start') || t.includes('sign') || t.includes('register'))).toBe(true);
  });

  test('displays stats section with correct class count', () => {
    renderLanding();
    // We updated to 5 disease classes
    expect(screen.getByText('5')).toBeInTheDocument();
  });

  test('displays feature cards', () => {
    renderLanding();
    // Check for common feature keywords
    expect(screen.getByText(/AI/i)).toBeInTheDocument();
  });
});

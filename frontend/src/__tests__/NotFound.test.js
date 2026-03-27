import React from 'react';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import NotFound from '../pages/NotFound';

function renderNotFound() {
  return render(
    <MemoryRouter>
      <NotFound />
    </MemoryRouter>
  );
}

describe('NotFound page', () => {
  test('renders 404 text', () => {
    renderNotFound();
    expect(screen.getByText('404')).toBeInTheDocument();
  });

  test('renders a back-to-home link', () => {
    renderNotFound();
    const link = screen.getByRole('link');
    expect(link).toHaveAttribute('href', '/');
  });

  test('displays a friendly message', () => {
    renderNotFound();
    expect(screen.getByText(/doesn.*t exist/i)).toBeInTheDocument();
  });
});

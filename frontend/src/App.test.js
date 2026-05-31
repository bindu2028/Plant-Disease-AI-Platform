import React from 'react';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';

// ── helpers ──────────────────────────────────────────────────────────
// Wrap component in all required providers (Router + Auth)
function renderWithProviders(ui, { route = '/', ...options } = {}) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <AuthProvider>{ui}</AuthProvider>
    </MemoryRouter>,
    options
  );
}

// ── mock api module ──────────────────────────────────────────────────
jest.mock('./services/api', () => {
  const mock = {
    get: jest.fn().mockRejectedValue({ response: { status: 401 } }),
    post: jest.fn(),
    put: jest.fn(),
    interceptors: {
      request: { use: jest.fn() },
      response: { use: jest.fn() },
    },
  };
  mock.create = jest.fn(() => mock);
  return {
    __esModule: true,
    default: mock,
    predictionService: {
      predictDisease: jest.fn(),
      predictDiseaseAsync: jest.fn(),
      predictCompound: jest.fn(),
      getHistory: jest.fn(),
      getResult: jest.fn(),
    },
    taskService: {
      getStatus: jest.fn(),
      getResult: jest.fn(),
      cancelTask: jest.fn(),
    },
  };
});

// Silence react-toastify in tests
jest.mock('react-toastify', () => ({
  toast: { success: jest.fn(), error: jest.fn(), info: jest.fn(), warn: jest.fn() },
  ToastContainer: () => null,
}));

// ── Import App AFTER mocks ──────────────────────────────────────────
import App from './App';

// ── Tests ────────────────────────────────────────────────────────────
describe('App component', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  test('renders landing page at root route when not authenticated', async () => {
    renderWithProviders(<App />, { route: '/' });
    // Landing page should contain the hero heading.
    expect(await screen.findByRole('heading', { name: /Diagnose crop stress/i })).toBeInTheDocument();
  });

  test('renders login page at /login', async () => {
    renderWithProviders(<App />, { route: '/login' });
    expect(await screen.findByPlaceholderText(/you@example.com/i)).toBeInTheDocument();
  });

  test('renders register page at /register', async () => {
    renderWithProviders(<App />, { route: '/register' });
    expect(await screen.findByRole('heading', { name: /Create Account/i })).toBeInTheDocument();
  });

  test('renders 404 page for unknown routes', async () => {
    renderWithProviders(<App />, { route: '/nonexistent' });
    expect(await screen.findByText(/404/i)).toBeInTheDocument();
  });

  test('redirects to login when accessing protected route unauthenticated', async () => {
    renderWithProviders(<App />, { route: '/dashboard' });
    // Should redirect to login page
    expect(await screen.findByPlaceholderText(/you@example.com/i)).toBeInTheDocument();
  });
});

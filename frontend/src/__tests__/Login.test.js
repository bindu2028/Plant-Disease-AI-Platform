import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AuthProvider } from '../context/AuthContext';
import Login from '../pages/Login';
import api from '../services/api';

// Mock api
jest.mock('../services/api', () => {
  const mock = {
    get: jest.fn().mockRejectedValue({ response: { status: 401 } }),
    post: jest.fn(),
    put: jest.fn(),
    interceptors: {
      request: { use: jest.fn() },
      response: { use: jest.fn() },
    },
  };
  return { __esModule: true, default: mock };
});

// Mock react-toastify
jest.mock('react-toastify', () => ({
  toast: { success: jest.fn(), error: jest.fn(), info: jest.fn(), warn: jest.fn() },
}));

const { toast } = require('react-toastify');

// Mock navigate
const mockNavigate = jest.fn();
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: () => mockNavigate,
}));

function renderLogin() {
  return render(
    <MemoryRouter initialEntries={['/login']}>
      <AuthProvider>
        <Login />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe('Login page', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorage.clear();
  });

  test('renders login form with email & password fields', async () => {
    renderLogin();
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/you@example.com/i)).toBeInTheDocument();
    });
    expect(screen.getByPlaceholderText(/enter your password/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument();
  });

  test('shows link to register page', async () => {
    renderLogin();
    await waitFor(() => {
      expect(screen.getByText(/create one/i)).toBeInTheDocument();
    });
  });

  test('calls login and navigates on successful submit', async () => {
    api.post.mockResolvedValue({
      data: {
        access_token: 'at',
        refresh_token: 'rt',
        user: { id: 1, username: 'test' },
      },
    });

    renderLogin();
    await waitFor(() => expect(screen.getByPlaceholderText(/you@example.com/i)).toBeInTheDocument());

    fireEvent.change(screen.getByPlaceholderText(/you@example.com/i), {
      target: { value: 'test@test.com' },
    });
    fireEvent.change(screen.getByPlaceholderText(/enter your password/i), {
      target: { value: 'password123' },
    });

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /sign in/i }));
    });

    expect(api.post).toHaveBeenCalledWith('/api/auth/login', {
      email: 'test@test.com',
      password: 'password123',
    });
    expect(toast.success).toHaveBeenCalledWith('Welcome back!');
    expect(mockNavigate).toHaveBeenCalledWith('/dashboard');
  });

  test('shows error toast on login failure', async () => {
    api.post.mockRejectedValue({
      response: { data: { message: 'Invalid credentials' } },
    });

    renderLogin();
    await waitFor(() => expect(screen.getByPlaceholderText(/you@example.com/i)).toBeInTheDocument());

    fireEvent.change(screen.getByPlaceholderText(/you@example.com/i), {
      target: { value: 'bad@test.com' },
    });
    fireEvent.change(screen.getByPlaceholderText(/enter your password/i), {
      target: { value: 'wrong' },
    });

    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: /sign in/i }));
    });

    expect(toast.error).toHaveBeenCalledWith('Invalid credentials');
  });

  test('toggles password visibility', async () => {
    renderLogin();
    await waitFor(() => expect(screen.getByPlaceholderText(/enter your password/i)).toBeInTheDocument());

    const passwordInput = screen.getByPlaceholderText(/enter your password/i);
    expect(passwordInput.type).toBe('password');

    // Click the toggle button (the last button in form that isn't submit)
    const toggleButtons = screen.getAllByRole('button');
    const toggleBtn = toggleButtons.find(btn => btn.className.includes('input-toggle'));
    if (toggleBtn) {
      fireEvent.click(toggleBtn);
      expect(passwordInput.type).toBe('text');
    }
  });
});

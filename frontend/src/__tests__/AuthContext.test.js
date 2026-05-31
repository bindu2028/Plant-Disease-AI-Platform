import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AuthProvider, useAuth } from '../context/AuthContext';
import api from '../services/api';

// Mock api
jest.mock('../services/api', () => {
  const mock = {
    get: jest.fn(),
    post: jest.fn(),
    put: jest.fn(),
    interceptors: {
      request: { use: jest.fn() },
      response: { use: jest.fn() },
    },
  };
  return { __esModule: true, default: mock };
});

// Helper to read context from inside provider
function AuthConsumer() {
  const { user, loading, login, register, logout, updateProfile } = useAuth();
  return (
    <div>
      <span data-testid="loading">{String(loading)}</span>
      <span data-testid="user">{user ? JSON.stringify(user) : 'null'}</span>
      <button data-testid="login-btn" onClick={() => login('test@example.com', 'pass')} />
      <button data-testid="register-btn" onClick={() => register('user', 'u@e.com', 'pass')} />
      <button data-testid="logout-btn" onClick={() => logout()} />
      <button data-testid="update-btn" onClick={() => updateProfile({ username: 'new' })} />
    </div>
  );
}

function renderAuth() {
  return render(
    <MemoryRouter>
      <AuthProvider>
        <AuthConsumer />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe('AuthContext', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorage.clear();
  });

  test('starts with loading=true then resolves to null user when no token', async () => {
    api.get.mockRejectedValue({ response: { status: 401 } });
    renderAuth();
    // After initial load, user should be null
    await waitFor(() => {
      expect(screen.getByTestId('loading').textContent).toBe('false');
    });
    expect(screen.getByTestId('user').textContent).toBe('null');
  });

  test('loads user from token on mount', async () => {
    localStorage.setItem('access_token', 'valid-token');
    api.get.mockResolvedValue({ data: { user: { id: 1, username: 'test' } } });

    renderAuth();

    await waitFor(() => {
      expect(screen.getByTestId('loading').textContent).toBe('false');
    });
    expect(screen.getByTestId('user').textContent).toContain('test');
    expect(api.get).toHaveBeenCalledWith('/api/auth/me');
  });

  test('login stores tokens and sets user', async () => {
    api.get.mockRejectedValue({ response: { status: 401 } });
    api.post.mockResolvedValue({
      data: {
        access_token: 'at',
        refresh_token: 'rt',
        user: { id: 1, username: 'alice' },
      },
    });

    renderAuth();
    await waitFor(() => expect(screen.getByTestId('loading').textContent).toBe('false'));

    await act(async () => {
      fireEvent.click(screen.getByTestId('login-btn'));
    });

    expect(api.post).toHaveBeenCalledWith('/api/auth/login', {
      email: 'test@example.com',
      password: 'pass',
    });
    expect(localStorage.getItem('access_token')).toBe('at');
    expect(localStorage.getItem('refresh_token')).toBe('rt');
    expect(screen.getByTestId('user').textContent).toContain('alice');
  });

  test('register stores tokens and sets user', async () => {
    api.get.mockRejectedValue({ response: { status: 401 } });
    api.post.mockResolvedValue({
      data: {
        access_token: 'at2',
        refresh_token: 'rt2',
        user: { id: 2, username: 'user' },
      },
    });

    renderAuth();
    await waitFor(() => expect(screen.getByTestId('loading').textContent).toBe('false'));

    await act(async () => {
      fireEvent.click(screen.getByTestId('register-btn'));
    });

    expect(api.post).toHaveBeenCalledWith('/api/auth/register', {
      username: 'user',
      email: 'u@e.com',
      password: 'pass',
    });
    expect(localStorage.getItem('access_token')).toBe('at2');
  });

  test('logout clears tokens and user', async () => {
    localStorage.setItem('access_token', 'tok');
    api.get.mockResolvedValue({ data: { user: { id: 1, username: 'bob' } } });
    api.post.mockResolvedValue({});

    renderAuth();
    await waitFor(() => expect(screen.getByTestId('user').textContent).toContain('bob'));

    await act(async () => {
      fireEvent.click(screen.getByTestId('logout-btn'));
    });

    expect(localStorage.getItem('access_token')).toBeNull();
    expect(screen.getByTestId('user').textContent).toBe('null');
  });

  test('updateProfile updates user state', async () => {
    localStorage.setItem('access_token', 'tok');
    api.get.mockResolvedValue({ data: { user: { id: 1, username: 'old' } } });
    api.put.mockResolvedValue({ data: { user: { id: 1, username: 'new' } } });

    renderAuth();
    await waitFor(() => expect(screen.getByTestId('user').textContent).toContain('old'));

    await act(async () => {
      fireEvent.click(screen.getByTestId('update-btn'));
    });

    expect(api.put).toHaveBeenCalledWith('/api/auth/me', { username: 'new' });
    expect(screen.getByTestId('user').textContent).toContain('new');
  });

  test('useAuth throws when used outside provider', () => {
    // Suppress console.error for expected error
    const spy = jest.spyOn(console, 'error').mockImplementation(() => {});
    expect(() => render(<AuthConsumer />)).toThrow('useAuth must be used within AuthProvider');
    spy.mockRestore();
  });
});

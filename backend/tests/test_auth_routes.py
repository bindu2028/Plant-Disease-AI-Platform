# Tests for authentication routes

import pytest
import json


class TestRegister:
    """Tests for user registration endpoint."""

    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post('/api/auth/register', json={
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'StrongPass1',
            'full_name': 'New User'
        })
        assert response.status_code in [200, 201]
        data = response.get_json()
        assert 'access_token' in data or 'message' in data

    def test_register_missing_username(self, client):
        """Test registration without username."""
        response = client.post('/api/auth/register', json={
            'email': 'nouser@example.com',
            'password': 'StrongPass1'
        })
        assert response.status_code == 400

    def test_register_missing_email(self, client):
        """Test registration without email."""
        response = client.post('/api/auth/register', json={
            'username': 'noemail',
            'password': 'StrongPass1'
        })
        assert response.status_code == 400

    def test_register_missing_password(self, client):
        """Test registration without password."""
        response = client.post('/api/auth/register', json={
            'username': 'nopass',
            'email': 'nopass@example.com'
        })
        assert response.status_code == 400

    def test_register_invalid_email(self, client):
        """Test registration with invalid email format."""
        response = client.post('/api/auth/register', json={
            'username': 'bademail',
            'email': 'not-an-email',
            'password': 'StrongPass1'
        })
        assert response.status_code == 400

    def test_register_weak_password(self, client):
        """Test registration with weak password."""
        response = client.post('/api/auth/register', json={
            'username': 'weakpass',
            'email': 'weak@example.com',
            'password': 'short'
        })
        assert response.status_code == 400

    def test_register_duplicate_username(self, client, sample_user):
        """Test registration with existing username."""
        response = client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'different@example.com',
            'password': 'StrongPass1'
        })
        assert response.status_code == 409

    def test_register_duplicate_email(self, client, sample_user):
        """Test registration with existing email."""
        response = client.post('/api/auth/register', json={
            'username': 'differentuser',
            'email': 'test@example.com',
            'password': 'StrongPass1'
        })
        assert response.status_code == 409

    def test_register_no_data(self, client):
        """Test registration with no JSON body."""
        response = client.post('/api/auth/register',
                               content_type='application/json')
        assert response.status_code == 400


class TestLogin:
    """Tests for user login endpoint."""

    def test_login_success(self, client, sample_user):
        """Test successful login."""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'TestPass123'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'access_token' in data
        assert 'refresh_token' in data

    def test_login_wrong_password(self, client, sample_user):
        """Test login with incorrect password."""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'WrongPassword1'
        })
        assert response.status_code == 401

    def test_login_nonexistent_email(self, client):
        """Test login with non-existent email."""
        response = client.post('/api/auth/login', json={
            'email': 'nobody@example.com',
            'password': 'SomePass123'
        })
        assert response.status_code == 401

    def test_login_missing_fields(self, client):
        """Test login with missing fields."""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com'
        })
        assert response.status_code == 400


class TestProtectedRoutes:
    """Tests for JWT-protected routes."""

    def test_access_protected_route_with_token(self, client, auth_headers):
        """Test accessing a protected route with a valid token."""
        response = client.get('/api/auth/me', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['username'] == 'testuser'

    def test_access_protected_route_without_token(self, client):
        """Test accessing a protected route without a token."""
        response = client.get('/api/auth/me')
        assert response.status_code == 401

    def test_access_protected_route_invalid_token(self, client):
        """Test accessing a protected route with an invalid token."""
        headers = {
            'Authorization': 'Bearer invalid.token.here',
            'Content-Type': 'application/json'
        }
        response = client.get('/api/auth/me', headers=headers)
        assert response.status_code in [401, 422]

    def test_logout(self, client, auth_headers):
        """Test user logout (token revocation)."""
        response = client.post('/api/auth/logout', headers=auth_headers)
        assert response.status_code == 200

    def test_refresh_token(self, client, sample_user):
        """Test token refresh."""
        # First login to get refresh token
        login_response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'TestPass123'
        })
        data = login_response.get_json()
        refresh_token = data.get('refresh_token', '')

        # Use refresh token
        response = client.post('/api/auth/refresh', headers={
            'Authorization': f'Bearer {refresh_token}',
            'Content-Type': 'application/json'
        })
        assert response.status_code == 200


class TestProfile:
    """Tests for profile management."""

    def test_get_profile(self, client, auth_headers):
        """Test getting user profile."""
        response = client.get('/api/auth/me', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert 'username' in data
        assert 'email' in data

    def test_update_profile(self, client, auth_headers):
        """Test updating user profile."""
        response = client.put('/api/auth/me', headers=auth_headers, json={
            'full_name': 'Updated Name'
        })
        assert response.status_code == 200

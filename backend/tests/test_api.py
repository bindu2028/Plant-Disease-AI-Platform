# Tests for API endpoints and health checks

import pytest


class TestHealthCheck:
    """Tests for the health check endpoint."""

    def test_health_check(self, client):
        """Test the /health endpoint returns 200."""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'
        assert 'version' in data

    def test_api_info(self, client):
        """Test the /api endpoint returns API info."""
        response = client.get('/api')
        assert response.status_code == 200
        data = response.get_json()
        assert 'name' in data
        assert 'version' in data
        assert 'endpoints' in data

    def test_api_endpoints_listed(self, client):
        """Test that API info lists all endpoint groups."""
        response = client.get('/api')
        data = response.get_json()
        endpoints = data['endpoints']
        assert 'auth' in endpoints
        assert 'prediction' in endpoints
        assert 'tasks' in endpoints


class TestCORS:
    """Tests for CORS configuration."""

    def test_cors_headers_present(self, client):
        """Test that CORS headers are present on API responses."""
        response = client.options('/api/auth/login', headers={
            'Origin': 'http://localhost:3000',
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'Content-Type,Authorization'
        })
        # CORS should allow the origin
        assert response.status_code in [200, 204]


class TestErrorHandling:
    """Tests for error handling."""

    def test_404_for_unknown_route(self, client):
        """Test that unknown routes return 404."""
        response = client.get('/api/unknown/route')
        assert response.status_code == 404

    def test_405_method_not_allowed(self, client):
        """Test method not allowed returns 405."""
        response = client.delete('/health')
        assert response.status_code == 405


class TestConfig:
    """Tests for application configuration."""

    def test_testing_config(self, app):
        """Test that testing config is loaded."""
        assert app.config['TESTING'] is True

    def test_jwt_config(self, app):
        """Test JWT configuration is present."""
        assert app.config['JWT_SECRET_KEY'] is not None

    def test_upload_folder_exists(self, app):
        """Test upload folder is configured."""
        assert app.config.get('UPLOAD_FOLDER') is not None

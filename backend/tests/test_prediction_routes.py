# Tests for prediction routes

import pytest
import io
import os


class TestDiseasePredictor:
    """Tests for disease prediction endpoints."""

    def test_predict_disease_no_image(self, client, auth_headers):
        """Test disease prediction without an image file."""
        response = client.post('/api/predict/disease',
                               headers=auth_headers)
        assert response.status_code == 400

    def test_predict_disease_invalid_format(self, client, auth_headers):
        """Test disease prediction with invalid file format."""
        data = {
            'image': (io.BytesIO(b'not an image'), 'test.txt')
        }
        headers = {'Authorization': auth_headers['Authorization']}
        response = client.post('/api/predict/disease',
                               data=data,
                               headers=headers,
                               content_type='multipart/form-data')
        assert response.status_code == 400

    def test_predict_disease_unauthorized(self, client):
        """Test disease prediction without authentication."""
        response = client.post('/api/predict/disease')
        assert response.status_code == 401

    def test_predict_disease_sync_no_image(self, client, auth_headers):
        """Test sync disease prediction without image."""
        response = client.post('/api/predict/disease/sync',
                               headers=auth_headers)
        assert response.status_code == 400

    def test_predict_disease_empty_filename(self, client, auth_headers):
        """Test disease prediction with empty filename."""
        data = {
            'image': (io.BytesIO(b''), '')
        }
        headers = {'Authorization': auth_headers['Authorization']}
        response = client.post('/api/predict/disease',
                               data=data,
                               headers=headers,
                               content_type='multipart/form-data')
        assert response.status_code == 400


class TestCompoundPredictor:
    """Tests for compound prediction endpoints."""

    def test_predict_compound_no_image(self, client, auth_headers):
        """Test compound prediction without an image."""
        response = client.post('/api/predict/compound',
                               headers=auth_headers)
        assert response.status_code == 400

    def test_predict_compound_unauthorized(self, client):
        """Test compound prediction without auth."""
        response = client.post('/api/predict/compound')
        assert response.status_code == 401


class TestPredictionHistory:
    """Tests for prediction history endpoints."""

    def test_get_history(self, client, auth_headers, sample_prediction):
        """Test getting prediction history."""
        response = client.get('/api/predict/history',
                              headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, (list, dict))

    def test_get_history_unauthorized(self, client):
        """Test getting history without authentication."""
        response = client.get('/api/predict/history')
        assert response.status_code == 401

    def test_get_prediction_detail(self, client, auth_headers, sample_prediction):
        """Test getting a specific prediction."""
        response = client.get(
            f'/api/predict/history/{sample_prediction.id}',
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_get_nonexistent_prediction(self, client, auth_headers):
        """Test getting a prediction that doesn't exist."""
        response = client.get('/api/predict/history/99999',
                              headers=auth_headers)
        assert response.status_code == 404


class TestFileUpload:
    """Tests for file upload handling."""

    def test_allowed_extensions_jpg(self, client, auth_headers):
        """Test that JPG files are accepted (format check only)."""
        data = {
            'image': (io.BytesIO(b'\xff\xd8\xff' + b'\x00' * 100), 'test.jpg')
        }
        headers = {'Authorization': auth_headers['Authorization']}
        response = client.post('/api/predict/disease',
                               data=data,
                               headers=headers,
                               content_type='multipart/form-data')
        # Should accept the file format (may fail on model loading, but not 400)
        assert response.status_code != 400 or 'File type' not in response.get_json().get('error', '')

    def test_allowed_extensions_png(self, client, auth_headers):
        """Test that PNG files are accepted (format check only)."""
        data = {
            'image': (io.BytesIO(b'\x89PNG\r\n\x1a\n' + b'\x00' * 100), 'test.png')
        }
        headers = {'Authorization': auth_headers['Authorization']}
        response = client.post('/api/predict/disease',
                               data=data,
                               headers=headers,
                               content_type='multipart/form-data')
        assert response.status_code != 400 or 'File type' not in response.get_json().get('error', '')

    def test_rejected_extension_pdf(self, client, auth_headers):
        """Test that PDF files are rejected."""
        data = {
            'image': (io.BytesIO(b'%PDF-1.4 fake pdf'), 'test.pdf')
        }
        headers = {'Authorization': auth_headers['Authorization']}
        response = client.post('/api/predict/disease',
                               data=data,
                               headers=headers,
                               content_type='multipart/form-data')
        assert response.status_code == 400

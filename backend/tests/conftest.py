# Pytest Configuration and Fixtures

import pytest
import os
import sys
import json
import tempfile

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import create_app
from models.user import db as _db, User, PredictionHistory


@pytest.fixture(scope='session')
def app():
    """Create application for testing."""
    os.environ['FLASK_ENV'] = 'testing'

    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'JWT_SECRET_KEY': 'test-secret-key',
        'WTF_CSRF_ENABLED': False,
        'UPLOAD_FOLDER': tempfile.mkdtemp(),
        'CELERY_BROKER_URL': 'memory://',
        'CELERY_RESULT_BACKEND': 'cache+memory://',
    })

    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture(scope='function')
def db(app):
    """Create a fresh database for each test."""
    with app.app_context():
        _db.create_all()
        yield _db
        _db.session.rollback()
        _db.drop_all()


@pytest.fixture
def client(app, db):
    """Create a test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create a test CLI runner."""
    return app.test_cli_runner()


@pytest.fixture
def sample_user(db):
    """Create a sample user for testing."""
    user = User(
        username='testuser',
        email='test@example.com',
        full_name='Test User'
    )
    user.set_password('TestPass123')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def admin_user(db):
    """Create an admin user for testing."""
    user = User(
        username='adminuser',
        email='admin@example.com',
        full_name='Admin User',
        is_admin=True
    )
    user.set_password('AdminPass123')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def auth_headers(client, sample_user):
    """Get authorization headers for a logged-in user."""
    response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'TestPass123'
    })
    data = response.get_json()
    token = data.get('access_token', '')
    return {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }


@pytest.fixture
def admin_auth_headers(client, admin_user):
    """Get authorization headers for an admin user."""
    response = client.post('/api/auth/login', json={
        'email': 'admin@example.com',
        'password': 'AdminPass123'
    })
    data = response.get_json()
    token = data.get('access_token', '')
    return {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }


@pytest.fixture
def sample_prediction(db, sample_user):
    """Create a sample prediction history entry."""
    prediction = PredictionHistory(
        user_id=sample_user.id,
        prediction_type='disease',
        predicted_class='Bacteria',
        confidence=0.95,
        all_predictions={'Bacteria': 0.95, 'Healthy': 0.03, 'Fungi': 0.01, 'Virus': 0.005, 'Pests': 0.005},
        status='completed'
    )
    db.session.add(prediction)
    db.session.commit()
    return prediction


@pytest.fixture
def temp_image():
    """Create a temporary test image file."""
    import io
    from PIL import Image

    img = Image.new('RGB', (224, 224), color='green')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes

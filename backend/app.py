# Plant Disease Detection & Natural Compound Classification API
# Tech Stack: Flask, JWT, Redis, Celery, CNN/ML

from flask import Flask, jsonify
from flask_cors import CORS
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from config import get_config
from models.user import init_db
from auth import init_jwt
from tasks import init_celery
from routes import auth_bp, prediction_bp, task_bp


def create_app(config_name=None):
    """Application factory for Flask app."""
    app = Flask(__name__)
    
    # Load configuration
    config_obj = get_config()
    app.config.from_object(config_obj)
    
    # Initialize extensions
    CORS(app, resources={
        r"/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Initialize MongoDB
    init_db(app)
    
    # Initialize JWT
    init_jwt(app)
    
    # Initialize Celery
    init_celery(app)
    
    # Create upload folder
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(task_bp)
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'Plant Disease Detection API',
            'version': '1.0.0'
        })
    
    # API info endpoint
    @app.route('/api', methods=['GET'])
    def api_info():
        return jsonify({
            'name': 'Plant Disease & Compound Classification API',
            'version': '1.0.0',
            'endpoints': {
                'auth': {
                    'register': 'POST /api/auth/register',
                    'login': 'POST /api/auth/login',
                    'refresh': 'POST /api/auth/refresh',
                    'logout': 'POST /api/auth/logout',
                    'profile': 'GET /api/auth/me',
                    'update_profile': 'PUT /api/auth/me',
                    'change_password': 'POST /api/auth/change-password'
                },
                'prediction': {
                    'disease_async': 'POST /api/predict/disease',
                    'disease_sync': 'POST /api/predict/disease/sync',
                    'compound': 'POST /api/predict/compound',
                    'history': 'GET /api/predict/history',
                    'detail': 'GET /api/predict/history/<id>'
                },
                'tasks': {
                    'status': 'GET /api/tasks/status/<task_id>',
                    'result': 'GET /api/tasks/result/<task_id>',
                    'cancel': 'POST /api/tasks/cancel/<task_id>'
                }
            }
        })
    
    return app


# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

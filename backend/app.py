# Plant Disease Detection & Natural Compound Classification API
# Tech Stack: Flask, JWT, Redis, Celery, CNN/ML

from datetime import datetime, timezone
import logging
import os
import sys
import time
import uuid

from flask import Flask, jsonify, g, request
from flask_cors import CORS
import redis

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from config import get_config
from models.user import get_db, init_db
from auth import init_jwt
from tasks import init_celery
from routes import auth_bp, prediction_bp, task_bp


APP_VERSION = '1.0.0'
_METRICS = {
    'requests_total': 0,
    'requests_by_status': {},
}


def _error_response(message, status_code=400, code='error'):
    return jsonify({
        'error': {
            'code': code,
            'message': message,
            'request_id': getattr(g, 'request_id', None),
        }
    }), status_code


def _configure_logging(app):
    log_level = getattr(logging, app.config.get('LOG_LEVEL', 'INFO'), logging.INFO)
    app.logger.setLevel(log_level)

    for handler in list(app.logger.handlers):
        app.logger.removeHandler(handler)

    handler = logging.StreamHandler()
    handler.setLevel(log_level)
    handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s %(name)s - %(message)s'
    ))
    app.logger.addHandler(handler)
    app.logger.propagate = False


def _dependency_readiness(app):
    deps = {
        'mongo': {'status': 'unknown', 'detail': None},
        'redis': {'status': 'unknown', 'detail': None},
    }

    # MongoDB
    try:
        db = get_db()
        if db is None:
            raise RuntimeError('Mongo database handle not initialized')
        db.command('ping')
        deps['mongo']['status'] = 'ok'
    except Exception as exc:
        deps['mongo']['status'] = 'error'
        deps['mongo']['detail'] = str(exc)

    # Redis
    try:
        client = redis.Redis.from_url(app.config.get('REDIS_URL', 'redis://localhost:6379/0'))
        client.ping()
        deps['redis']['status'] = 'ok'
    except Exception as exc:
        deps['redis']['status'] = 'error'
        deps['redis']['detail'] = str(exc)

    ready = all(item['status'] == 'ok' for item in deps.values())
    return ready, deps


def create_app(config_name=None):
    """Application factory for Flask app."""
    app = Flask(__name__)
    
    # Load configuration
    config_obj = get_config()
    app.config.from_object(config_obj)

    # Development mode: allow running without full dependencies (DB/JWT) for local testing
    # Enable by setting DEV_MODE=1 in the environment when running the app.
    dev_mode = os.environ.get('DEV_MODE', '0') in ('1', 'true', 'True')
    app.config['DEV_MODE'] = dev_mode

    # Logging
    _configure_logging(app)
    
    # Initialize extensions
    CORS(app, resources={
        r"/*": {
            "origins": app.config.get('CORS_ORIGINS', ['http://localhost:3000']),
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "X-Request-ID"]
        }
    })
    
    # Initialize optional services. When DEV_MODE is enabled we skip expensive
    # external dependencies so the backend can run locally for integration tests.
    if not app.config.get('DEV_MODE', False):
        # Initialize MongoDB
        init_db(app)
        # Initialize JWT
        init_jwt(app)
        # Initialize Celery
        init_celery(app)
    else:
        app.logger.info('Running in DEV_MODE: skipping DB, JWT and Celery initialization')
    
    # Create upload folder
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(task_bp)

    @app.before_request
    def before_request_logging():
        g.request_start = time.time()
        g.request_id = request.headers.get('X-Request-ID') or str(uuid.uuid4())
        _METRICS['requests_total'] += 1

    @app.after_request
    def after_request_logging(response):
        status_key = str(response.status_code)
        _METRICS['requests_by_status'][status_key] = _METRICS['requests_by_status'].get(status_key, 0) + 1

        elapsed_ms = int((time.time() - getattr(g, 'request_start', time.time())) * 1000)
        response.headers['X-Request-ID'] = getattr(g, 'request_id', '')
        app.logger.info(
            'request_id=%s method=%s path=%s status=%s duration_ms=%s remote=%s',
            getattr(g, 'request_id', None),
            request.method,
            request.path,
            response.status_code,
            elapsed_ms,
            request.remote_addr,
        )
        return response
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'Plant Disease Detection API',
            'version': APP_VERSION,
            'environment': app.config.get('APP_ENV', 'development'),
            'timestamp': datetime.now(timezone.utc).isoformat(),
        })

    # Readiness endpoint with dependency probes
    @app.route('/health/ready', methods=['GET'])
    def health_ready():
        ready, deps = _dependency_readiness(app)
        status_code = 200 if ready else 503
        return jsonify({
            'status': 'ready' if ready else 'not_ready',
            'service': 'Plant Disease Detection API',
            'version': APP_VERSION,
            'environment': app.config.get('APP_ENV', 'development'),
            'dependencies': deps,
            'timestamp': datetime.now(timezone.utc).isoformat(),
        }), status_code

    # Basic metrics endpoint (Prometheus text format)
    @app.route('/metrics', methods=['GET'])
    def metrics():
        lines = [
            '# HELP plant_api_requests_total Total HTTP requests handled by the API',
            '# TYPE plant_api_requests_total counter',
            f"plant_api_requests_total {_METRICS['requests_total']}",
        ]
        for status_code, count in sorted(_METRICS['requests_by_status'].items()):
            lines.append(f'plant_api_requests_by_status_total{{status="{status_code}"}} {count}')
        return '\n'.join(lines) + '\n', 200, {'Content-Type': 'text/plain; version=0.0.4; charset=utf-8'}
    
    # API info endpoint
    @app.route('/api', methods=['GET'])
    def api_info():
        return jsonify({
            'name': 'Plant Disease & Compound Classification API',
            'version': APP_VERSION,
            'contracts': {
                'json': '/api/contracts',
            },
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

    @app.route('/api/contracts', methods=['GET'])
    def api_contracts():
        contract_path = os.path.join(os.path.dirname(__file__), 'api_contract.json')
        if not os.path.exists(contract_path):
            return _error_response('API contract file not found', 404, 'contract_not_found')
        try:
            import json
            with open(contract_path, 'r', encoding='utf-8') as f:
                contract = json.load(f)
            return jsonify(contract)
        except Exception as exc:
            app.logger.exception('Failed to load API contract: %s', exc)
            return _error_response('Failed to load API contract', 500, 'contract_load_failed')

    # Standardized error handlers
    @app.errorhandler(400)
    def handle_400(_err):
        return _error_response('Bad request', 400, 'bad_request')

    @app.errorhandler(401)
    def handle_401(_err):
        return _error_response('Unauthorized', 401, 'unauthorized')

    @app.errorhandler(403)
    def handle_403(_err):
        return _error_response('Forbidden', 403, 'forbidden')

    @app.errorhandler(404)
    def handle_404(_err):
        return _error_response('Resource not found', 404, 'not_found')

    @app.errorhandler(413)
    def handle_413(_err):
        return _error_response('Payload too large', 413, 'payload_too_large')

    @app.errorhandler(500)
    def handle_500(err):
        app.logger.exception('Unhandled server error: %s', err)
        return _error_response('Internal server error', 500, 'internal_error')
    
    return app


# Create app instance
app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

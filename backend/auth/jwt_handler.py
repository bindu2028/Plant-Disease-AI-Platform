# JWT Handler and Initialization

from flask_jwt_extended import JWTManager, create_access_token, create_refresh_token, get_jwt_identity
from datetime import datetime

jwt = JWTManager()

# Store for revoked tokens (in production, use Redis)
revoked_tokens = set()


def init_jwt(app):
    """Initialize JWT with the Flask app."""
    jwt.init_app(app)
    
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        """Check if the token has been revoked."""
        jti = jwt_payload['jti']
        return jti in revoked_tokens
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        """Handle revoked token access attempts."""
        return {
            'error': 'Token has been revoked',
            'message': 'Please log in again'
        }, 401
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        """Handle expired token access attempts."""
        return {
            'error': 'Token has expired',
            'message': 'Please refresh your token or log in again'
        }, 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        """Handle invalid token access attempts."""
        return {
            'error': 'Invalid token',
            'message': str(error)
        }, 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        """Handle missing token access attempts."""
        return {
            'error': 'Authorization required',
            'message': 'Please provide a valid access token'
        }, 401


def generate_tokens(user_id):
    """Generate access and refresh tokens for a user."""
    access_token = create_access_token(identity=str(user_id))
    refresh_token = create_refresh_token(identity=str(user_id))
    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'Bearer'
    }


def revoke_token(jti):
    """Revoke a token by its JTI."""
    revoked_tokens.add(jti)


def is_token_revoked(jti):
    """Check if a token is revoked."""
    return jti in revoked_tokens

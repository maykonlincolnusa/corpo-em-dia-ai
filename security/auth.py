from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from config import FLASK_SECRET_KEY
from functools import wraps
from flask import request, jsonify


_serializer = URLSafeTimedSerializer(FLASK_SECRET_KEY)


def generate_token(data: dict) -> str:
    """Generate a signed token for a small payload (data should be JSON serializable)."""
    return _serializer.dumps(data)


def verify_token(token: str, max_age: int = 3600):
    """Verify a token and return payload or None if invalid/expired."""
    try:
        payload = _serializer.loads(token, max_age=max_age)
        return payload
    except SignatureExpired:
        return None
    except BadSignature:
        return None


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1]

        if not token:
            return jsonify({'message': 'Token is missing'}), 401

        data = verify_token(token)
        if data is None:
            return jsonify({'message': 'Token invalid or expired'}), 401

        # Attach user payload to request for handlers
        request.user = data
        return f(*args, **kwargs)

    return decorated

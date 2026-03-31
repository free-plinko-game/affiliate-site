import os
from flask import Blueprint, request, jsonify

api_bp = Blueprint('api', __name__, url_prefix='/api')


def require_internal_key():
    api_key = os.environ.get('INTERNAL_API_KEY', '')
    if not api_key:
        return None
    provided = request.headers.get('X-Internal-Key', '')
    if provided != api_key:
        return jsonify({'success': False, 'error': 'Invalid or missing API key'}), 401
    return None

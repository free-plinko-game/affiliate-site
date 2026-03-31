from flask import request, jsonify
from api import api_bp, require_internal_key
from services.publish_service import validate_publish_payload, publish_page


@api_bp.route('/publish', methods=['POST'])
def publish():
    auth_error = require_internal_key()
    if auth_error:
        return auth_error

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body must be JSON'}), 400

    validation_error = validate_publish_payload(data)
    if validation_error:
        return jsonify({'success': False, 'error': validation_error}), 400

    result = publish_page(data)
    return jsonify({'success': True, 'data': result}), 201

from flask import request, jsonify
from api import api_bp, require_internal_key
from services.bookmaker_service import (
    get_active_bookmakers, get_bookmaker_by_slug,
    validate_bookmaker_payload, create_bookmaker, update_bookmaker,
)
from services.bonus_service import (
    validate_bonus_payload, create_bonus, update_bonus,
)
from services.content_service import (
    get_content_references, validate_content_reference_payload,
    create_content_reference,
)


# ── Bookmakers ──

@api_bp.route('/bookmakers', methods=['GET'])
def list_bookmakers():
    result = get_active_bookmakers()
    return jsonify({'success': True, 'data': result})


@api_bp.route('/bookmakers', methods=['POST'])
def create_bookmaker_route():
    auth_error = require_internal_key()
    if auth_error:
        return auth_error

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body must be JSON'}), 400

    validation_error = validate_bookmaker_payload(data)
    if validation_error:
        return jsonify({'success': False, 'error': validation_error}), 400

    result, error = create_bookmaker(data)
    if error:
        return jsonify({'success': False, 'error': error}), 409

    return jsonify({'success': True, 'data': result}), 201


@api_bp.route('/bookmakers/<int:bookmaker_id>', methods=['PUT'])
def update_bookmaker_route(bookmaker_id):
    auth_error = require_internal_key()
    if auth_error:
        return auth_error

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body must be JSON'}), 400

    result = update_bookmaker(bookmaker_id, data)
    if result is None:
        return jsonify({'success': False, 'error': f'Bookmaker {bookmaker_id} not found'}), 404

    return jsonify({'success': True, 'data': result})


@api_bp.route('/bookmakers/<slug>', methods=['GET'])
def get_bookmaker_route(slug):
    auth_error = require_internal_key()
    if auth_error:
        return auth_error

    result = get_bookmaker_by_slug(slug)
    if result is None:
        return jsonify({'success': False, 'error': f"Bookmaker '{slug}' not found"}), 404

    return jsonify({'success': True, 'data': result})


# ── Bonuses ──

@api_bp.route('/bonuses', methods=['POST'])
def create_bonus_route():
    auth_error = require_internal_key()
    if auth_error:
        return auth_error

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body must be JSON'}), 400

    validation_error = validate_bonus_payload(data)
    if validation_error:
        return jsonify({'success': False, 'error': validation_error}), 400

    result = create_bonus(data)
    return jsonify({'success': True, 'data': result}), 201


@api_bp.route('/bonuses/<int:bonus_id>', methods=['PUT'])
def update_bonus_route(bonus_id):
    auth_error = require_internal_key()
    if auth_error:
        return auth_error

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body must be JSON'}), 400

    result = update_bonus(bonus_id, data)
    if result is None:
        return jsonify({'success': False, 'error': f'Bonus {bonus_id} not found'}), 404

    return jsonify({'success': True, 'data': result})


# ── Content References ──

@api_bp.route('/content-references', methods=['GET'])
def list_content_references():
    bookmaker_id = request.args.get('bookmaker_id', type=int)
    if bookmaker_id is None:
        return jsonify({'success': False, 'error': 'bookmaker_id query parameter required'}), 400
    result = get_content_references(bookmaker_id)
    return jsonify({'success': True, 'data': result})


@api_bp.route('/content-references', methods=['POST'])
def create_content_reference_route():
    auth_error = require_internal_key()
    if auth_error:
        return auth_error

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body must be JSON'}), 400

    validation_error = validate_content_reference_payload(data)
    if validation_error:
        return jsonify({'success': False, 'error': validation_error}), 400

    result = create_content_reference(data)
    return jsonify({'success': True, 'data': result}), 201

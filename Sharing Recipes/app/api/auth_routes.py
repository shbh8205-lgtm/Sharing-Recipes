from flask import Blueprint, jsonify, request, session

from app.config import Config
from app.services.auth_service import AuthService
from app.services.recipe_service import load_user, requires_manager_role


auth_bp = Blueprint('auth_bp', __name__)
auth_service = AuthService()


@auth_bp.route('/log_in', methods=['POST'])
def login_user():
    data = request.get_json(silent=True) or {}
    user = auth_service.authenticate_user(data.get('user_id'), data.get('password'))

    if not user:
        return jsonify({'message': 'User not found or incorrect password'}), 401

    # שמירת המשתמש ב-session חתום (Flask signed session, מבוסס SECRET_KEY) -
    # ולא ב-cookie גולמי, כדי שלא ניתן יהיה לזייף אותו מצד הלקוח.
    session.clear()
    session['user_id'] = user.user_id

    return jsonify({
        'message': 'Logged in successfully!',
        'user_name': user.name,
        'role': user.role.value
    }), 200


@auth_bp.route('/sign_up', methods=['POST'])
def register_user():
    data = request.get_json(silent=True) or {}

    try:
        user = auth_service.register_user(data, admin_id=Config.ADMIN_ID)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 500

    session.clear()
    session['user_id'] = user.user_id

    return jsonify({'message': 'User created'}), 201


@auth_bp.route('/log_out', methods=['POST'])
def logout_user():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200


@auth_bp.route('/be_uploader', methods=['PATCH'])
def request_uploader_permission():
    """Step 1: a logged-in user requests uploader access. This only marks
    the request (role -> Content) - a Manager must still approve it via
    /give_permission before the user can actually upload."""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not logged in'}), 401

    user = load_user(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    updated_user = auth_service.request_uploader_role(user.user_id)
    if not updated_user:
        return jsonify({'error': 'Could not update user role'}), 500

    return jsonify({'message': 'Uploader permission requested, pending manager approval'}), 200


@auth_bp.route('/give_permission', methods=['PATCH'])
@requires_manager_role
def give_permission():
    """Step 2: a Manager approves a user's pending uploader request."""
    data = request.get_json(silent=True) or {}
    target_user_id = data.get('user_id')

    if not target_user_id:
        return jsonify({'error': 'user_id is required'}), 400

    updated_user, error = auth_service.approve_uploader(target_user_id)
    if error:
        return jsonify({'message': error}), 400

    return jsonify({
        'message': f"{updated_user.name}'s permissions have been changed to content uploader."
    }), 200


@auth_bp.route('/delete_user', methods=['DELETE'])
@requires_manager_role
def delete_user_route():
    data = request.get_json(silent=True) or {}
    target_user_id = data.get('user_id')

    if not target_user_id:
        return jsonify({'error': 'user_id is required'}), 400

    deleted = auth_service.delete_user(target_user_id)
    if not deleted:
        return jsonify({'message': f'User {target_user_id} not found!'}), 404

    return jsonify({'message': f'User {target_user_id} deleted successfully!'}), 200

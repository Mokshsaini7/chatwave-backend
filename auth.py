from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import create_user, verify_user, get_user_by_id
import re

auth_bp = Blueprint('auth', __name__)


def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None


def validate_password(password):
    return len(password) >= 6


# ─── SIGNUP ────────────────────────────────────────────────────────────────────

@auth_bp.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json()

    # Validation
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not username or len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters'}), 400

    if not validate_email(email):
        return jsonify({'error': 'Invalid email address'}), 400

    if not validate_password(password):
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    try:
        user_id = create_user(username, email, password)
        access_token = create_access_token(identity=str(user_id))

        return jsonify({
            'message': 'Account created successfully!',
            'token': access_token,
            'user': {
                'id': user_id,
                'username': username,
                'email': email
            }
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        return jsonify({'error': 'Something went wrong. Try again!'}), 500


# ─── LOGIN ─────────────────────────────────────────────────────────────────────

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400

    user = verify_user(email, password)

    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401

    access_token = create_access_token(identity=str(user['id']))

    return jsonify({
        'message': 'Login successful!',
        'token': access_token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email']
        }
    }), 200


# ─── GET CURRENT USER ──────────────────────────────────────────────────────────

@auth_bp.route('/api/me', methods=['GET'])
@jwt_required()
def get_me():
    user_id = int(get_jwt_identity())
    user = get_user_by_id(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({'user': user}), 200

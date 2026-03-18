from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import (
    get_all_users_except, get_conversation,
    mark_messages_read, get_unread_count, get_user_by_id
)

chat_bp = Blueprint('chat', __name__)


# ─── GET ALL USERS (for sidebar) ───────────────────────────────────────────────

@chat_bp.route('/api/users', methods=['GET'])
@jwt_required()
def get_users():
    current_user_id = int(get_jwt_identity())
    users = get_all_users_except(current_user_id)
    unread = get_unread_count(current_user_id)

    # Add unread count to each user
    for user in users:
        user['unread_count'] = unread.get(user['id'], 0)

    return jsonify({'users': users}), 200


# ─── GET CONVERSATION HISTORY ──────────────────────────────────────────────────

@chat_bp.route('/api/messages/<int:other_user_id>', methods=['GET'])
@jwt_required()
def get_messages(other_user_id):
    current_user_id = int(get_jwt_identity())

    # Check if other user exists
    other_user = get_user_by_id(other_user_id)
    if not other_user:
        return jsonify({'error': 'User not found'}), 404

    # Get conversation
    messages = get_conversation(current_user_id, other_user_id)

    # Mark messages as read
    mark_messages_read(other_user_id, current_user_id)

    return jsonify({
        'messages': messages,
        'other_user': other_user
    }), 200

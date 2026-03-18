from flask_socketio import emit, join_room, leave_room
from flask_jwt_extended import decode_token
from models import save_message, set_user_online_status, get_user_by_id
from datetime import datetime

# Track connected users: {user_id: socket_id}
connected_users = {}


def get_room_name(user1_id, user2_id):
    """Create a unique room name for two users (sorted so it's consistent)"""
    ids = sorted([int(user1_id), int(user2_id)])
    return f"room_{ids[0]}_{ids[1]}"


def register_socket_events(socketio):

    @socketio.on('connect')
    def handle_connect(auth):
        """User connected - verify JWT and set online"""
        try:
            token = auth.get('token') if auth else None
            if not token:
                return False  # Reject connection

            decoded = decode_token(token)
            user_id = int(decoded['sub'])

            # Store connection
            from flask import request
            connected_users[user_id] = request.sid

            # Set online in DB
            set_user_online_status(user_id, True)

            # Join personal room (for receiving DMs)
            join_room(f"user_{user_id}")

            # Notify all users about online status
            emit('user_status', {
                'user_id': user_id,
                'is_online': True
            }, broadcast=True)

            print(f"✅ User {user_id} connected")

        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False


    @socketio.on('disconnect')
    def handle_disconnect():
        """User disconnected - set offline"""
        from flask import request
        # Find which user disconnected
        user_id = None
        for uid, sid in connected_users.items():
            if sid == request.sid:
                user_id = uid
                break

        if user_id:
            del connected_users[user_id]
            set_user_online_status(user_id, False)

            # Notify everyone
            emit('user_status', {
                'user_id': user_id,
                'is_online': False
            }, broadcast=True)

            print(f"👋 User {user_id} disconnected")


    @socketio.on('join_chat')
    def handle_join_chat(data):
        """User opens a chat with someone"""
        try:
            token = data.get('token')
            other_user_id = int(data.get('other_user_id'))

            decoded = decode_token(token)
            current_user_id = int(decoded['sub'])

            room = get_room_name(current_user_id, other_user_id)
            join_room(room)

            emit('joined_chat', {'room': room, 'status': 'ok'})
        except Exception as e:
            emit('error', {'message': str(e)})


    @socketio.on('send_message')
    def handle_send_message(data):
        """Handle sending a real-time message"""
        try:
            token = data.get('token')
            receiver_id = int(data.get('receiver_id'))
            content = data.get('content', '').strip()

            if not content:
                emit('error', {'message': 'Message cannot be empty'})
                return

            decoded = decode_token(token)
            sender_id = int(decoded['sub'])

            # Save to DB
            msg_id = save_message(sender_id, receiver_id, content)

            # Get sender info
            sender = get_user_by_id(sender_id)

            # Build message object
            message = {
                'id': msg_id,
                'sender_id': sender_id,
                'receiver_id': receiver_id,
                'content': content,
                'sender_name': sender['username'],
                'created_at': datetime.now().isoformat(),
                'is_read': 0
            }

            # Emit to the chat room (both users see it)
            room = get_room_name(sender_id, receiver_id)
            emit('new_message', message, room=room)

            # Also notify receiver in their personal room (for notification)
            emit('message_notification', {
                'from_user_id': sender_id,
                'from_username': sender['username'],
                'preview': content[:50]
            }, room=f"user_{receiver_id}")

            print(f"💬 Message from {sender_id} to {receiver_id}: {content[:30]}")

        except Exception as e:
            emit('error', {'message': str(e)})
            print(f"❌ Message error: {e}")


    @socketio.on('typing')
    def handle_typing(data):
        """Handle typing indicator"""
        try:
            token = data.get('token')
            receiver_id = int(data.get('receiver_id'))
            is_typing = data.get('is_typing', False)

            decoded = decode_token(token)
            sender_id = int(decoded['sub'])

            room = get_room_name(sender_id, receiver_id)

            # Emit to room but exclude sender
            emit('typing_indicator', {
                'user_id': sender_id,
                'is_typing': is_typing
            }, room=room, include_self=False)

        except Exception as e:
            pass  # Typing errors are non-critical

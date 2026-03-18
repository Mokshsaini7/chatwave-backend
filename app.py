from flask import Flask
from flask_socketio import SocketIO
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config
from models import init_db
from auth import auth_bp
from chat import chat_bp
from socket_events import register_socket_events

# ─── APP SETUP ────────────────────────────────────────────────────────────────

app = Flask(__name__)
app.config.from_object(Config)

# Extensions
CORS(app, origins="*")
jwt = JWTManager(app)
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode='threading',
    logger=False,
    engineio_logger=False
)

# Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(chat_bp)

# Socket events
register_socket_events(socketio)

# ─── HEALTH CHECK ─────────────────────────────────────────────────────────────

@app.route('/')
def health():
    return {'status': 'ChatApp Backend Running! 🚀'}, 200


# ─── JWT ERROR HANDLERS ───────────────────────────────────────────────────────

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_data):
    return {'error': 'Token expired. Please login again.'}, 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return {'error': 'Invalid token.'}, 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return {'error': 'Authorization token required.'}, 401


# ─── RUN ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()  # Create tables if not exist
    print("🚀 ChatApp Backend starting on http://localhost:5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)

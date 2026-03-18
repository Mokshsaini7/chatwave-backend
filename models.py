import sqlite3
import bcrypt
from datetime import datetime
from config import Config


def get_db():
    """Get database connection"""
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row  # Returns dict-like rows
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize database with tables"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_online INTEGER DEFAULT 0,
            last_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_id) REFERENCES users(id),
            FOREIGN KEY (receiver_id) REFERENCES users(id)
        );
    ''')

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")


# ─── USER OPERATIONS ───────────────────────────────────────────────────────────

def create_user(username, email, password):
    """Create a new user with hashed password"""
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError as e:
        if 'username' in str(e):
            raise ValueError("Username already taken!")
        elif 'email' in str(e):
            raise ValueError("Email already registered!")
        raise e


def verify_user(email, password):
    """Verify user credentials"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()

    if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        return dict(user)
    return None


def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, email, is_online, last_seen, created_at FROM users WHERE id = ?",
        (user_id,)
    )
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None


def get_all_users_except(current_user_id):
    """Get all users except the current logged-in user"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT id, username, email, is_online, last_seen 
           FROM users 
           WHERE id != ? 
           ORDER BY is_online DESC, username ASC""",
        (current_user_id,)
    )
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return users


def set_user_online_status(user_id, is_online):
    """Update user online/offline status"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET is_online = ?, last_seen = ? WHERE id = ?",
        (1 if is_online else 0, datetime.now().isoformat(), user_id)
    )
    conn.commit()
    conn.close()


# ─── MESSAGE OPERATIONS ────────────────────────────────────────────────────────

def save_message(sender_id, receiver_id, content):
    """Save a message to database"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO messages (sender_id, receiver_id, content) VALUES (?, ?, ?)",
        (sender_id, receiver_id, content)
    )
    conn.commit()
    msg_id = cursor.lastrowid
    conn.close()
    return msg_id


def get_conversation(user1_id, user2_id, limit=50):
    """Get conversation between two users"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT m.id, m.content, m.created_at, m.is_read,
                  m.sender_id, m.receiver_id,
                  u.username as sender_name
           FROM messages m
           JOIN users u ON m.sender_id = u.id
           WHERE (m.sender_id = ? AND m.receiver_id = ?)
              OR (m.sender_id = ? AND m.receiver_id = ?)
           ORDER BY m.created_at ASC
           LIMIT ?""",
        (user1_id, user2_id, user2_id, user1_id, limit)
    )
    messages = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return messages


def mark_messages_read(sender_id, receiver_id):
    """Mark messages as read"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE messages SET is_read = 1 WHERE sender_id = ? AND receiver_id = ?",
        (sender_id, receiver_id)
    )
    conn.commit()
    conn.close()


def get_unread_count(user_id):
    """Get unread message count per sender"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT sender_id, COUNT(*) as count 
           FROM messages 
           WHERE receiver_id = ? AND is_read = 0
           GROUP BY sender_id""",
        (user_id,)
    )
    result = {row['sender_id']: row['count'] for row in cursor.fetchall()}
    conn.close()
    return result

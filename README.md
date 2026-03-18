# ChatWave — Complete Chat App 🚀
### Full-Stack Real-Time Chat | Flask + SocketIO + Vanilla JS

---

## 🏃 Quick Start (Local)

### Step 1: Backend Setup

```bash
# Backend folder mein jao
cd chatapp/backend

# Virtual environment banao
python -m venv venv

# Activate karo
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Dependencies install karo
pip install -r requirements.txt

# Server start karo
python app.py
```

Server `http://localhost:5000` pe chalega ✅

### Step 2: Frontend

```bash
# Option 1: Simple (direct open)
# frontend/index.html ko browser mein open karo

# Option 2: Local server (recommended)
cd chatapp/frontend
python -m http.server 8080
# Then open: http://localhost:8080
```

### Step 3: Test karo!
1. http://localhost:8080 open karo
2. Signup karo (do alag accounts)
3. Dono accounts se login karke chat karo!

---

## 🌐 API Reference

### Auth Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/signup | New account |
| POST | /api/login | Login |
| GET | /api/me | Current user info |

### Chat Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/users | All users list |
| GET | /api/messages/{user_id} | Chat history |

### Socket Events
| Event | Direction | Description |
|-------|-----------|-------------|
| connect | Client→Server | Connect with JWT |
| send_message | Client→Server | Send message |
| new_message | Server→Client | Receive message |
| typing | Client→Server | Typing status |
| typing_indicator | Server→Client | Show typing |
| user_status | Server→Client | Online/offline |
| join_chat | Client→Server | Join chat room |

---

## ☁️ Deployment Guide

### Backend → Render.com (Free!)

**Step 1:** GitHub pe push karo

```bash
git init
git add .
git commit -m "ChatWave backend"
git remote add origin https://github.com/yourname/chatwave.git
git push origin main
```

**Step 2:** render.com pe jao
- "New Web Service" click karo
- GitHub repo connect karo
- Settings:
  - **Build Command:** `pip install -r requirements.txt`
  - **Start Command:** `python app.py`
  - **Environment:** Python 3

**Step 3:** Environment Variables add karo:
```
SECRET_KEY = your-random-secret-key-here
JWT_SECRET_KEY = another-random-jwt-secret
```

**Step 4:** Deploy! URL milega like: `https://chatwave-xyz.onrender.com`

---

### Frontend → Vercel (Free!)

**Step 1:** vercel.com pe account banao

**Step 2:** Frontend folder ko deploy karo:
```bash
npm install -g vercel
cd chatapp/frontend
vercel
```

Ya phir: GitHub se directly Vercel connect karo

**Step 3:** `chat.html` aur `index.html` mein API URL update karo:
```javascript
// Purana:
const API = 'http://localhost:5000';

// Naya:
const API = 'https://chatwave-xyz.onrender.com';
```

---

### Android App

**Step 1:** Android Studio install karo

**Step 2:** New Project → Empty Activity

**Step 3:** `MainActivity.java` copy karo (android/ folder se)

**Step 4:** `AndroidManifest.xml` mein permissions add karo:
```xml
<uses-permission android:name="android.permission.INTERNET"/>
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
<uses-permission android:name="android.permission.VIBRATE"/>
```

**Step 5:** FRONTEND_URL change karo:
```java
private static final String FRONTEND_URL = "https://your-frontend.vercel.app";
```

**Step 6:** Build → Generate Signed APK → Done! 🎉

---

## 🔒 Security Checklist

- [x] Passwords bcrypt se hash ho rahe hain
- [x] JWT tokens use ho rahe hain
- [x] SQL Injection se protected (parameterized queries)
- [x] XSS se protected (escapeHtml function)
- [ ] Rate limiting add karo (production mein)
- [ ] HTTPS use karo (Render auto-karta hai)
- [ ] SECRET_KEY environment variable mein rakhna (hardcode mat karo!)

---

## 🚀 Bonus Features (Next Steps)

### 1. Push Notifications (Firebase)
```bash
pip install firebase-admin
```
- Firebase Console pe project banao
- Service Account key download karo
- Socket event mein notification trigger karo

### 2. Dark/Light Mode
```javascript
// Add to chat.js
function toggleTheme() {
  document.documentElement.classList.toggle('light');
  localStorage.setItem('theme', document.documentElement.classList.contains('light') ? 'light' : 'dark');
}
```

### 3. Media/Image Sharing
- Multer (Node) ya Flask-Upload use karo
- Images S3/Cloudinary pe store karo
- Message mein image URL store karo

### 4. Group Chat
- `groups` table add karo DB mein
- `group_messages` table
- Socket mein group room support

### 5. Read Receipts (Real-time)
- Socket event `message_read` emit karo
- Double tick update karo real-time

### 6. Message Search
```sql
SELECT * FROM messages WHERE content LIKE '%search_term%' AND (sender_id = ? OR receiver_id = ?)
```

---

## 🐛 Common Issues & Fixes

| Problem | Fix |
|---------|-----|
| CORS Error | Backend mein CORS_ORIGINS set karo |
| Socket not connecting | Token check karo, backend running hai? |
| 'localhost' Android mein kaam nahi | IP address use karo (192.168.x.x) |
| DB locked error | Single connection use karo |
| JWT expired | Token refresh implement karo |

---

## 📁 File Structure

```
chatapp/
├── backend/
│   ├── app.py              ← Main entry point
│   ├── config.py           ← Configuration
│   ├── models.py           ← Database operations
│   ├── auth.py             ← Auth API routes
│   ├── chat.py             ← Chat API routes
│   ├── socket_events.py    ← WebSocket events
│   └── requirements.txt    ← Dependencies
│
├── frontend/
│   ├── index.html          ← Login/Signup
│   └── chat.html           ← Main chat UI
│
└── android/
    └── MainActivity.java   ← Android WebView
```

---

Made with ❤️ | ChatWave

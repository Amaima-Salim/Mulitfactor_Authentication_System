# 🌐 Web Application Layer

This folder contains the **WEB INTERFACE** implementation - how users interact with the security system through a browser.

---

## 📁 Files in This Folder

### 1. **auth.py** - Authentication Routes
**Purpose:** HTTP endpoints for login, register, TOTP verification

**Routes:**
- `GET/POST /register` - User registration
- `GET /setup-mfa` - QR code display after registration
- `GET/POST /login` - Password authentication (Factor 1)
- `GET/POST /verify-totp` - TOTP verification (Factor 2)
- `GET /logout` - End session
- `GET /register-simple` - No-JavaScript registration

**How it works:**
1. User submits form (POST request)
2. Validate inputs
3. Call security functions (from utils.py)
4. Update database
5. Redirect or show error

---

### 2. **routes.py** - Application Routes
**Purpose:** Main application pages after login

**Routes:**
- `GET /` - Homepage (redirects to login)
- `GET /dashboard` - User dashboard (after login)
- `GET /profile` - User profile with login history

---

### 3. **__init__.py** - Flask App Factory
**Purpose:** Creates and configures Flask application

**Sets up:**
- Database (SQLAlchemy)
- Login manager (Flask-Login)
- CSRF protection (Flask-WTF)
- Rate limiting (Flask-Limiter)
- Blueprints (auth, main)

---

### 4. **run.py** - Server Entry Point
**Purpose:** Starts the development server

```python
python run.py
# Server runs on http://127.0.0.1:8000
```

---

### 5. **templates/** - HTML Files

**Base Template:**
- `base.html` - Navigation, alerts, footer

**Authentication Pages:**
- `login.html` - Password login form
- `register.html` - User registration form
- `register_simple.html` - No-JavaScript version
- `setup_mfa.html` - QR code display
- `verify_totp.html` - TOTP code input

**Application Pages:**
- `index.html` - Homepage
- `dashboard.html` - User dashboard
- `profile.html` - User profile

---

### 6. **static/** - CSS & JavaScript

**CSS:**
- `static/css/style.css` - Custom styling

**JavaScript:**
- `static/js/main.js` - Client-side features:
  - Password strength indicator
  - Form validation
  - TOTP auto-submit (6 digits)
  - Alert auto-dismiss
  - Loading spinners

---

### 7. **requirements.txt** - Dependencies

Python packages needed:
- Flask 3.0.0 - Web framework
- Flask-SQLAlchemy 3.1.1 - Database ORM
- Flask-Login 0.6.3 - Session management
- Flask-WTF 1.2.1 - CSRF protection
- Flask-Limiter 3.5.0 - Rate limiting
- bcrypt 4.1.2 - Password hashing
- pyotp 2.9.0 - TOTP implementation
- qrcode 7.4.2 - QR code generation
- Pillow 10.1.0 - Image processing
- python-dotenv 1.0.0 - Environment variables

---

## 🔄 User Flow Through Web Interface

### Registration Flow
```
User visits: /auth/register
    ↓
Fills form: username, email, password
    ↓
POST /auth/register
    ↓
[auth.py validates inputs]
    ↓
[hash_password() called]
    ↓
[generate_totp_secret() called]
    ↓
User created in database
    ↓
Redirect to: /auth/setup-mfa
    ↓
Display QR code
    ↓
User scans with phone app
    ↓
Setup complete!
```

### Login Flow
```
User visits: /auth/login
    ↓
Enters: username + password
    ↓
POST /auth/login
    ↓
[verify_password() checks hash]
    ↓
If valid → Redirect to /auth/verify-totp
    ↓
User enters: 6-digit TOTP code
    ↓
POST /auth/verify-totp
    ↓
[verify_totp() checks code]
    ↓
If valid → Create session
    ↓
Redirect to: /dashboard
    ↓
User is logged in!
```

---

## 🎨 Frontend Features

### User Experience Enhancements

**1. Real-Time Password Strength**
```javascript
// As user types password
"password" → "Weak" (red)
"Password1" → "Medium" (yellow)
"Password123" → "Strong" (green)
```

**2. Password Match Indicator**
```javascript
// Confirms passwords match
password: "Hello123"
confirm: "Hello123" → ✓ Passwords match (green)
confirm: "Hello12" → ✗ Do not match (red)
```

**3. TOTP Auto-Submit**
```javascript
// When 6 digits entered
User types: "1" "2" "3" "4" "5" "6"
→ Automatically submits form
→ No need to click button
```

**4. Loading States**
```javascript
// Button shows processing
Click "Register" → Button shows "Processing..."
→ Prevents double-submission
→ Clear visual feedback
```

**5. Alert Auto-Dismiss**
```javascript
// Success/error messages
Show alert → Wait 5 seconds → Auto-dismiss
→ Clean interface
```

---

## 🛡️ Web Security Features

### 1. CSRF Protection
Every form includes:
```html
<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
```

**Why:** Prevents Cross-Site Request Forgery attacks

### 2. Rate Limiting
```python
@limiter.limit("10 per hour", methods=["POST"])
```

**Applied to:**
- POST /register (10 attempts/hour)
- POST /login (10 attempts/15 min)
- POST /verify-totp (10 attempts/15 min)

**Why:** Prevents brute force attacks

### 3. Input Validation
**Client-side (JavaScript):**
- Immediate feedback
- Better user experience

**Server-side (Python):**
- Cannot be bypassed
- Real security enforcement

### 4. HTTPOnly Cookies
```python
SESSION_COOKIE_HTTPONLY = True
```

**Why:** JavaScript cannot access session cookie (prevents XSS)

### 5. Session Timeout
```python
PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
```

**Why:** Forces re-authentication after inactivity

---

## 📱 Responsive Design

**Bootstrap 5.3:**
- Mobile-friendly layout
- Responsive navigation
- Card-based design
- Grid system for layouts

**Works on:**
- Desktop browsers
- Tablets
- Mobile phones
- Different screen sizes

---

## 🎯 How to Run

```bash
cd web_application
pip install -r requirements.txt
python run.py
```

Open browser: http://127.0.0.1:8000

---

## 🧪 Testing Web Features

### Test Registration
1. Visit: http://127.0.0.1:8000/auth/register-simple
2. Fill form with valid data
3. Should redirect to QR code page

### Test Login
1. Visit: http://127.0.0.1:8000/auth/login
2. Username: `demo`
3. Password: `Demo1234`
4. TOTP: Code from authenticator app
5. Should access dashboard

### Test Rate Limiting
1. Try to login 11 times rapidly
2. Should see "429 Too Many Requests"
3. Wait 15 minutes, try again

### Test CSRF Protection
1. Create form without csrf_token
2. Submit to /auth/register
3. Should be rejected

---

## 🔗 Integration with Security Core

**Web layer calls security functions:**

```python
# In auth.py (Web layer)
from app.utils import hash_password, verify_password, verify_totp

# Registration
password_hash = hash_password(password)  # Calls IS security function
totp_secret = generate_totp_secret()     # Calls IS security function

# Login
if verify_password(password, user.password_hash):  # IS function
    # Password correct

if verify_totp(user.totp_secret, totp_code):      # IS function
    # TOTP correct
```

**Separation of Concerns:**
- Web layer: HTTP requests, HTML rendering, user interaction
- Security layer: Cryptography, validation, authentication logic

---

## 📊 Web Architecture

```
User Browser
    ↓ (HTTP Request)
Flask Routes (auth.py, routes.py)
    ↓ (Calls)
Security Functions (utils.py)
    ↓ (Uses)
Database Models (models.py)
    ↓ (Stores)
SQLite Database
```

---

## 🎓 Key Concepts for Presentation

### MVC Pattern
- **Model:** Database (models.py)
- **View:** Templates (HTML files)
- **Controller:** Routes (auth.py, routes.py)

### RESTful Routes
- `GET /login` - Display login form
- `POST /login` - Process login
- `GET /dashboard` - Show dashboard
- `POST /logout` - End session

### Session Management
- User logs in → Session created
- Session ID stored in cookie
- Cookie sent with each request
- Server validates session ID

---

## 🔍 Common Web Security Issues (We Prevent)

| Attack | How We Prevent |
|--------|---------------|
| CSRF | CSRF tokens on all forms |
| XSS | HTMLOnly cookies, input sanitization |
| SQL Injection | SQLAlchemy ORM (parameterized queries) |
| Brute Force | Rate limiting |
| Session Hijacking | HTTPOnly + session timeout |
| Clickjacking | Could add X-Frame-Options header |

---

## 📖 Technologies Used

- **Backend:** Flask (Python web framework)
- **Frontend:** Bootstrap 5 + JavaScript
- **Templating:** Jinja2 (Flask default)
- **Database ORM:** SQLAlchemy
- **Forms:** Flask-WTF
- **Authentication:** Flask-Login
- **Rate Limiting:** Flask-Limiter

---

**This folder represents the WEB INTERFACE - how users interact with the security system.**

For the pure security implementation, see `../is_security_core/`

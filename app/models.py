"""
Database Models for Multi-Factor Authentication System

This module defines the database schema for user management and authentication logging.
Demonstrates security concepts: secure storage, audit logging, and session management.
"""

from app import db
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin, db.Model):
    """
    User model for authentication and MFA.

    Security Features Demonstrated:
    1. Password Hashing: password_hash stores bcrypt hash (never plain text)
    2. TOTP Secret: totp_secret stores shared secret for second factor
    3. Audit Trail: created_at, last_login, login_attempts for monitoring
    4. Account Protection: login_attempts tracks failed logins for lockout

    Database Design:
    - Indexed username for fast lookups
    - Unique constraints on username and email
    - Nullable last_login (NULL on first registration)
    """
    __tablename__ = 'users'

    # Primary identifier
    id = db.Column(db.Integer, primary_key=True)

    # User credentials (First Factor: Something you know)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)  # Never store plain password!

    # MFA credentials (Second Factor: Something you have)
    totp_secret = db.Column(db.String(32), nullable=False)  # Base32-encoded TOTP secret
    is_mfa_enabled = db.Column(db.Boolean, default=True)    # Allow disabling MFA (not recommended)

    # Audit and security tracking
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)               # Track last successful login
    login_attempts = db.Column(db.Integer, default=0)  # Count failed attempts for lockout
    
    def __repr__(self):
        return f'<User {self.username}>'

    def update_last_login(self):
        """Update last login timestamp and reset failed attempts counter."""
        self.last_login = datetime.utcnow()
        self.login_attempts = 0
        db.session.commit()

    def increment_login_attempts(self):
        """Increment failed login counter (used for account lockout)."""
        self.login_attempts += 1
        db.session.commit()

    def reset_login_attempts(self):
        """Reset failed login counter (called after successful login)."""
        self.login_attempts = 0
        db.session.commit()


class LoginLog(db.Model):
    """
    Login audit log for security monitoring.

    Security Features Demonstrated:
    - Comprehensive logging of all login attempts
    - Tracks both successful and failed authentication
    - Records IP address and user agent for forensics
    - Helps detect suspicious activity and brute force attacks

    Status Values:
    - 'success': Successful login (passed both password and TOTP)
    - 'failed_password': Failed password authentication
    - 'failed_totp': Failed TOTP verification
    """
    __tablename__ = 'login_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ip_address = db.Column(db.String(45))      # IPv4 or IPv6 address
    user_agent = db.Column(db.String(255))     # Browser/device information
    status = db.Column(db.String(20))          # success, failed_password, failed_totp
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to User model
    user = db.relationship('User', backref=db.backref('login_logs', lazy=True))
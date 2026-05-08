"""
Utility functions for Multi-Factor Authentication System

This module contains security-related utility functions demonstrating:
1. Password Hashing and Salting (using bcrypt)
2. Time-based One-Time Password (TOTP) generation (RFC 6238)
3. QR Code generation for authenticator apps
4. Input validation for security
"""

import bcrypt
import pyotp
import qrcode
import io
import base64
from flask import current_app

# ============================================================================
# PASSWORD SECURITY FUNCTIONS
# Security Concept: Password Hashing and Salting
# ============================================================================

def hash_password(password):
    """
    Hash password using bcrypt with automatic salt generation.

    Security Features:
    - Uses bcrypt (adaptive hash function designed for passwords)
    - Automatically generates random salt
    - Computationally expensive (protects against brute force)
    - Salt is stored with hash (prevents rainbow table attacks)

    Args:
        password (str): Plain text password from user

    Returns:
        str: Hashed password with embedded salt (safe to store in database)
    """
    salt = bcrypt.gensalt()  # Generate random salt
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password, password_hash):
    """
    Verify password against stored hash.

    Security Features:
    - Uses constant-time comparison (prevents timing attacks)
    - Salt is extracted from stored hash automatically

    Args:
        password (str): Plain text password to verify
        password_hash (str): Stored hashed password

    Returns:
        bool: True if password matches, False otherwise
    """
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

# ============================================================================
# TOTP (Time-based One-Time Password) FUNCTIONS
# Security Concept: Second Factor Authentication (RFC 6238)
# ============================================================================

def generate_totp_secret():
    """
    Generate random base32-encoded secret for TOTP.

    Security Features:
    - Cryptographically secure random generation
    - Base32 encoding (compatible with authenticator apps)
    - Shared secret between server and user's device

    Returns:
        str: Random base32-encoded secret (store securely in database)
    """
    return pyotp.random_base32()

def generate_totp_uri(username, secret):
    """
    Generate otpauth:// URI for authenticator apps (Google Authenticator, Authy, etc.)

    The URI contains:
    - Protocol: otpauth://totp/
    - Issuer: Application name
    - Account: Username
    - Secret: TOTP secret key

    Args:
        username (str): User's username
        secret (str): User's TOTP secret

    Returns:
        str: otpauth URI that can be encoded in QR code
    """
    issuer = current_app.config.get('TOTP_ISSUER_NAME', 'MFA System')
    return pyotp.totp.TOTP(secret).provisioning_uri(
        name=username,
        issuer_name=issuer
    )

def generate_qr_code(data):
    """
    Generate QR code image from data (used for TOTP setup).

    Security Consideration:
    - QR code contains sensitive secret - show only once during setup
    - Returns base64-encoded image for direct HTML embedding

    Args:
        data (str): Data to encode (typically otpauth:// URI)

    Returns:
        str: Base64-encoded PNG image as data URI
    """
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # Convert to base64 for embedding in HTML
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_str = base64.b64encode(buffer.getvalue()).decode()

    return f"data:image/png;base64,{img_str}"

def verify_totp(secret, token):
    """
    Verify TOTP token against user's secret.

    Security Features:
    - Time-based: Codes expire after 30 seconds
    - valid_window=1: Accepts codes from previous/current/next time window
      (prevents issues with clock skew)
    - One-time use: Each code is valid for limited time

    Args:
        secret (str): User's TOTP secret
        token (str): 6-digit code from authenticator app

    Returns:
        bool: True if token is valid, False otherwise
    """
    totp = pyotp.TOTP(secret)
    return totp.verify(token, valid_window=1)

# ============================================================================
# INPUT VALIDATION FUNCTIONS
# Security Concept: Defense in Depth
# ============================================================================

def validate_password_strength(password):
    """
    Validate password strength requirements.

    Security Requirements:
    - Minimum 8 characters (prevents weak passwords)
    - At least one uppercase letter (increases complexity)
    - At least one lowercase letter (increases complexity)
    - At least one digit (increases complexity)

    Args:
        password (str): Password to validate

    Returns:
        list: List of error messages (empty if password is strong)
    """
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")

    if not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter")

    if not any(c.islower() for c in password):
        errors.append("Password must contain at least one lowercase letter")

    if not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one digit")

    return errors

def validate_username(username):
    """
    Validate username format.

    Security Considerations:
    - Alphanumeric only (prevents injection attacks)
    - Length limits (prevents DoS attacks)
    - Simple format (reduces attack surface)

    Args:
        username (str): Username to validate

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"

    if len(username) > 20:
        return False, "Username must be less than 20 characters"

    if not username.isalnum():
        return False, "Username must contain only letters and numbers"

    return True, ""

def validate_email(email):
    """
    Validate email format using regex.

    Security Considerations:
    - Basic format validation
    - Prevents obviously invalid emails
    - Simple pattern (reduces regex complexity attacks)

    Args:
        email (str): Email address to validate

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True, ""
    return False, "Invalid email format"
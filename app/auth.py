from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db, limiter
from app.models import User, LoginLog
from app.utils import (
    hash_password, verify_password, generate_totp_secret,
    generate_totp_uri, generate_qr_code, verify_totp,
    validate_password_strength, validate_username, validate_email
)

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register-simple', methods=['GET'])
def register_simple():
    """Simple registration page without JavaScript for testing"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('register_simple.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit("10 per hour", methods=["POST"])  # Only limit POST, not GET
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        valid_username, msg = validate_username(username)
        if not valid_username:
            flash(msg, 'danger')
            return render_template('register.html')
        
        valid_email, msg = validate_email(email)
        if not valid_email:
            flash(msg, 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('register.html')
        
        password_errors = validate_password_strength(password)
        if password_errors:
            for error in password_errors:
                flash(error, 'danger')
            return render_template('register.html')
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return render_template('register.html')
        
        # Create new user
        password_hash = hash_password(password)
        totp_secret = generate_totp_secret()
        
        new_user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            totp_secret=totp_secret
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Store user_id in session for MFA setup
        session['pending_user_id'] = new_user.id
        flash('Registration successful! Please set up your MFA.', 'success')
        return redirect(url_for('auth.setup_mfa'))
    
    return render_template('register.html')

@auth_bp.route('/setup-mfa')
def setup_mfa():
    user_id = session.get('pending_user_id')
    if not user_id:
        flash('Invalid session', 'danger')
        return redirect(url_for('auth.register'))
    
    user = User.query.get(user_id)
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('auth.register'))
    
    # Generate QR code
    totp_uri = generate_totp_uri(user.username, user.totp_secret)
    qr_code = generate_qr_code(totp_uri)
    
    return render_template('setup_mfa.html', 
                          qr_code=qr_code, 
                          secret=user.totp_secret,
                          username=user.username)

@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per 15 minutes", methods=["POST"])  # Only limit POST, not GET
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(username=username).first()
        
        if not user or not verify_password(password, user.password_hash):
            # Log failed attempt
            if user:
                user.increment_login_attempts()
                log = LoginLog(
                    user_id=user.id,
                    ip_address=request.remote_addr,
                    user_agent=request.user_agent.string[:255],
                    status='failed_password'
                )
                db.session.add(log)
                db.session.commit()

            flash('Invalid username or password', 'danger')
            return render_template('login.html')
        
        # Check if account is locked
        if user.login_attempts >= 5:
            flash('Account locked due to too many failed attempts. Please contact support.', 'danger')
            return render_template('login.html')
        
        # Password correct, proceed to TOTP
        session['pending_login_user_id'] = user.id
        return redirect(url_for('auth.verify_totp_route'))

    
    return render_template('login.html')

@auth_bp.route('/verify-totp', methods=['GET', 'POST'])
@limiter.limit("10 per 15 minutes", methods=["POST"])  # Only limit POST, not GET
def verify_totp_route():
    user_id = session.get('pending_login_user_id')
    if not user_id:
        flash('Please login first', 'warning')
        return redirect(url_for('auth.login'))
    
    user = User.query.get(user_id)
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        totp_code = request.form.get('totp_code', '').strip()
        
        if verify_totp(user.totp_secret, totp_code):
            # Successful login
            login_user(user)
            user.update_last_login()
            
            # Log successful login
            log = LoginLog(
                user_id=user.id,
                ip_address=request.remote_addr,
                user_agent=request.user_agent.string[:255],
                status='success'
            )
            db.session.add(log)
            db.session.commit()
            
            # Clear pending session
            session.pop('pending_login_user_id', None)
            
            flash('Login successful!', 'success')
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.dashboard'))
        else:
            # Failed TOTP
            user.increment_login_attempts()
            log = LoginLog(
                user_id=user.id,
                ip_address=request.remote_addr,
                user_agent=request.user_agent.string[:255],
                status='failed_totp'
            )
            db.session.add(log)
            db.session.commit()
            
            flash('Invalid TOTP code', 'danger')
    
    return render_template('verify_totp.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    # Clear MFA / pending login session variables
    session.pop('pending_login_user_id', None)
    session.pop('pending_user_id', None)
    
    flash('You have been logged out', 'info')
    return redirect(url_for('auth.login'))

from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models import LoginLog
from sqlalchemy import desc

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    recent_logins = LoginLog.query.filter_by(
        user_id=current_user.id
    ).order_by(desc(LoginLog.timestamp)).limit(10).all()
    
    return render_template('dashboard.html', recent_logins=recent_logins)

@main_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html')
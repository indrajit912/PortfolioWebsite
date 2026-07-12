import secrets
from datetime import datetime, timedelta
from functools import wraps
from flask import abort, flash, redirect, url_for, current_app
from flask_login import current_user
from app.extensions import db
from app.models import OTP, Admin, Customer
from app.services.email_service import EmailService

def generate_otp_code():
    """Generates a cryptographically secure 6-digit numerical OTP code."""
    # Generate 6 digits securely
    return "".join([str(secrets.randbelow(10)) for _ in range(6)])

def create_and_send_otp(email, purpose, name=None):
    """
    Generates a secure 6-digit OTP, applies a 60-second rate-limiting guard,
    persists the code to the database, and dispatches the email.
    """
    # 1. Rate Limiting Check (max 1 request per 60 seconds per email)
    now = datetime.utcnow()
    recent_otp = OTP.query.filter_by(email=email, is_used=False).order_by(OTP.created_at.desc()).first()
    if recent_otp:
        time_elapsed = (now - recent_otp.created_at).total_seconds()
        if time_elapsed < 60:
            wait_time = int(60 - time_elapsed)
            return False, f"Please wait {wait_time} seconds before requesting a new code."

    # 2. Generate and store OTP
    code = generate_otp_code()
    expires_at = now + timedelta(minutes=10)
    
    otp_record = OTP(
        email=email,
        code=code,
        purpose=purpose,
        expires_at=expires_at
    )
    
    db.session.add(otp_record)
    db.session.commit()
    
    # 3. Dispatch the OTP via Email Service
    try:
        if purpose == 'customer_login':
            EmailService.send_customer_otp(email, name or "Valued Client", code)
        else:
            # admin login or reset
            EmailService.send_admin_otp(email, code, purpose=purpose)
        return True, None
    except Exception as e:
        db.session.delete(otp_record)
        db.session.commit()
        current_app.logger.error(f"Failed to dispatch OTP email: {e}")
        return False, "Unable to send verification email. Please try again later."

def verify_otp_code(email, code, purpose):
    """
    Verifies that a matching, unused, and unexpired OTP exists for the email and purpose.
    Marks the OTP as used immediately upon success.
    """
    otp_record = OTP.query.filter_by(
        email=email,
        code=code,
        purpose=purpose,
        is_used=False
    ).order_by(OTP.created_at.desc()).first()
    
    if not otp_record or not otp_record.is_valid():
        return False
        
    # Mark OTP as used
    otp_record.is_used = True
    db.session.commit()
    return True

# --- Authentication Decorators ---

def admin_required(f):
    """Ensures logged-in user is an Admin and has cleared the first-login password force change."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this section.", "warning")
            return redirect(url_for('admin.login'))
            
        # Verify the logged-in user prefix corresponds to an Admin
        if not current_user.get_id().startswith('admin:'):
            flash("Unauthorized access. Admin privileges required.", "danger")
            return redirect(url_for('main.index'))
            
        # Check if password change is forced
        if current_user.must_change_password:
            flash("You must update your default password before accessing the dashboard.", "warning")
            return redirect(url_for('admin.force_password_change'))
            
        return f(*args, **kwargs)
    return decorated_function

def customer_required(f):
    """Ensures logged-in user is a Customer."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to track your projects.", "warning")
            return redirect(url_for('portal.login'))
            
        if not current_user.get_id().startswith('customer:'):
            flash("Access denied. Customer portal requires client authentication.", "danger")
            return redirect(url_for('main.index'))
            
        return f(*args, **kwargs)
    return decorated_function

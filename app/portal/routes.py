from flask import render_template, redirect, url_for, flash, request, session, abort
from flask_login import login_user, logout_user, current_user, login_required
from app.extensions import db
from app.portal import portal
from app.models import Customer, Project, ChatMessage
from app.portal.forms import CustomerLoginForm, CustomerVerifyOTPForm, CustomerChatForm
from app.utils.security import create_and_send_otp, verify_otp_code, customer_required

@portal.route('/login', methods=['GET', 'POST'])
def login():
    """Customer passwordless login email submission form."""
    if current_user.is_authenticated and current_user.get_id().startswith('customer:'):
        return redirect(url_for('portal.dashboard'))
        
    form = CustomerLoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        
        # Verify that customer email is registered (i.e. has submitted a project)
        customer = Customer.query.filter_by(email=email).first()
        if not customer:
            flash("This email address is not registered. Please submit a project inquiry on the Contact page first.", "warning")
            return redirect(url_for('portal.login'))
            
        # Create and send OTP code
        success, message = create_and_send_otp(email, purpose='customer_login', name=customer.name)
        if success:
            session['customer_login_email'] = email
            flash("A 6-digit verification code was sent to your email address.", "success")
            return redirect(url_for('portal.verify'))
        else:
            flash(message, "danger")
            
    return render_template('portal/login.html', form=form)

@portal.route('/verify', methods=['GET', 'POST'])
def verify():
    """Validates the OTP code sent to the customer's email and completes authentication."""
    email = session.get('customer_login_email')
    if not email:
        flash("No login session is active. Please enter your email first.", "warning")
        return redirect(url_for('portal.login'))
        
    form = CustomerVerifyOTPForm()
    if form.validate_on_submit():
        otp_code = form.otp_code.data.strip()
        
        # Validate OTP
        if verify_otp_code(email, otp_code, purpose='customer_login'):
            customer = Customer.query.filter_by(email=email).first()
            if customer:
                login_user(customer)
                session.pop('customer_login_email', None)
                flash("Successfully authenticated! Welcome to your project portal.", "success")
                return redirect(url_for('portal.dashboard'))
            else:
                flash("An account error occurred.", "danger")
        else:
            flash("Invalid or expired verification code. Please request a new one.", "danger")
            
    return render_template('portal/verify.html', form=form, email=email)

@portal.route('/dashboard')
@customer_required
def dashboard():
    """Displays a list of the customer's own projects and their statuses."""
    # Current customer projects are fetched via the relationship
    projects = current_user.projects
    return render_template('portal/dashboard.html', projects=projects)

@portal.route('/project/<project_id>', methods=['GET', 'POST'])
@customer_required
def project_detail(project_id):
    """Displays tracking status, quotation info, and messaging board for a single client project."""
    project = db.session.get(Project, project_id)
    
    # Secure access: Project must exist and belong to the logged-in customer
    if not project or project.customer_id != current_user.id:
        abort(403) # Forbidden
        
    chat_form = CustomerChatForm()
    
    if chat_form.validate_on_submit():
        message = ChatMessage(
            project_id=project.id,
            sender_role='customer',
            sender_name=current_user.name,
            content=chat_form.content.data.strip()
        )
        db.session.add(message)
        db.session.commit()
        
        flash("Message sent.", "success")
        return redirect(url_for('portal.project_detail', project_id=project.id))
        
    return render_template(
        'portal/project_detail.html',
        project=project,
        chat_form=chat_form
    )

@portal.route('/logout')
@login_required
def logout():
    """Logs out the customer and terminates the session."""
    logout_user()
    flash("You have logged out of the portal.", "info")
    return redirect(url_for('main.index'))

from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, current_user, login_required
from app.extensions import db
from app.admin import admin
from app.models import Admin, Customer, Project, ChatMessage, ProjectUpdate, ProjectStatus
from app.admin.forms import (
    AdminLoginForm, AdminForcePasswordChangeForm, AdminChangePasswordForm, 
    AdminRecoveryRequestForm, AdminResetPasswordForm, ProjectManageForm, AdminChatForm
)
from app.utils.security import create_and_send_otp, verify_otp_code, admin_required

@admin.route('/login', methods=['GET', 'POST'])
def login():
    """Administrator login view."""
    # Redirect if already logged in as admin
    if current_user.is_authenticated and current_user.get_id().startswith('admin:'):
        return redirect(url_for('admin.dashboard'))
        
    form = AdminLoginForm()
    if form.validate_on_submit():
        admin_email = form.email.data.strip()
        password = form.password.data
        
        # Load admin from database
        admin_user = Admin.query.filter_by(email=admin_email).first()
        
        if admin_user and admin_user.check_password(password):
            login_user(admin_user)
            
            # Check if password change is forced
            if admin_user.must_change_password:
                flash("Welcome! Since this is your first login, you must update your password.", "warning")
                return redirect(url_for('admin.force_password_change'))
                
            flash("Welcome back, Indrajit! Secure admin session initiated.", "success")
            return redirect(url_for('admin.dashboard'))
        else:
            flash("Invalid email or password. Access denied.", "danger")
            
    return render_template('admin/login.html', form=form)

@admin.route('/force-password-change', methods=['GET', 'POST'])
@login_required
def force_password_change():
    """Forces administrative password change on first-time authentication."""
    # Ensure current user is indeed an admin
    if not current_user.get_id().startswith('admin:'):
        flash("Unauthorized.", "danger")
        return redirect(url_for('main.index'))
        
    # Redirect if password change is already completed
    if not current_user.must_change_password:
        return redirect(url_for('admin.dashboard'))
        
    form = AdminForcePasswordChangeForm()
    if form.validate_on_submit():
        new_password = form.new_password.data
        
        # Update credentials
        current_user.set_password(new_password)
        current_user.must_change_password = False
        db.session.commit()
        
        flash("Password updated successfully! Admin dashboard unlocked.", "success")
        return redirect(url_for('admin.dashboard'))
        
    return render_template('admin/force_password_change.html', form=form)

@admin.route('/recovery', methods=['GET', 'POST'])
def recovery():
    """Initiates administrative password recovery via email OTP."""
    form = AdminRecoveryRequestForm()
    if form.validate_on_submit():
        email = form.email.data.strip()
        admin_email = current_app.config.get('ADMIN_EMAIL')
        
        # Verify if request matches default admin email
        if email != admin_email:
            # We display success message anyway to prevent email enumeration attacks
            flash("If the email matches our records, a security OTP has been sent.", "info")
            session['recovery_email'] = email
            return redirect(url_for('admin.reset_password'))
            
        # Create and send OTP
        success, message = create_and_send_otp(email, purpose='admin_reset')
        if success:
            flash("A secure verification OTP has been sent to your email address.", "success")
            session['recovery_email'] = email
            return redirect(url_for('admin.reset_password'))
        else:
            flash(message, "danger")
            
    return render_template('admin/recovery.html', form=form)

@admin.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Validates OTP and resets administrative password."""
    email = session.get('recovery_email')
    if not email:
        flash("No active password recovery session found.", "warning")
        return redirect(url_for('admin.recovery'))
        
    form = AdminResetPasswordForm()
    if form.validate_on_submit():
        otp_code = form.otp_code.data.strip()
        new_password = form.new_password.data
        
        # Validate OTP
        if verify_otp_code(email, otp_code, purpose='admin_reset'):
            admin_user = Admin.query.filter_by(email=email).first()
            if admin_user:
                admin_user.set_password(new_password)
                admin_user.must_change_password = False
                db.session.commit()
                
                # Clear session
                session.pop('recovery_email', None)
                
                flash("Your password has been reset successfully. You can now log in.", "success")
                return redirect(url_for('admin.login'))
            else:
                flash("Admin account error occurred.", "danger")
        else:
            flash("Invalid or expired OTP code. Please try again.", "danger")
            
    return render_template('admin/reset_password.html', form=form, email=email)

@admin.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard lists all submitted client projects with search/filters."""
    search_query = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    
    # Query structure
    query = Project.query
    
    # Filter by Status
    if status_filter:
        try:
            status_enum = ProjectStatus[status_filter]
            query = query.filter(Project.status == status_enum)
        except KeyError:
            pass
            
    # Search filter (joins customer)
    if search_query:
        query = query.join(Customer).filter(
            (Project.title.ilike(f"%{search_query}%")) |
            (Project.description.ilike(f"%{search_query}%")) |
            (Customer.email.ilike(f"%{search_query}%")) |
            (Customer.name.ilike(f"%{search_query}%"))
        )
        
    # Execute query
    projects = query.order_by(Project.created_at.desc()).all()
    
    return render_template(
        'admin/dashboard.html',
        projects=projects,
        search_query=search_query,
        status_filter=status_filter,
        statuses=ProjectStatus
    )

@admin.route('/project/<project_id>', methods=['GET', 'POST'])
@admin_required
def project_detail(project_id):
    """View details of a single project, edit status, assign quotation, and read/write chat."""
    project = db.session.get(Project, project_id)
    if not project:
        flash("Project not found.", "danger")
        return redirect(url_for('admin.dashboard'))
        
    manage_form = ProjectManageForm()
    chat_form = AdminChatForm()
    
    if manage_form.validate_on_submit() and 'manage_project' in request.form:
        old_status = project.status
        new_status = ProjectStatus[manage_form.status.data]
        
        # Update project parameters
        project.status = new_status
        project.quotation = manage_form.quotation.data
        project.payment_status = manage_form.payment_status.data
        project.description = manage_form.description.data
        project.internal_notes = manage_form.internal_notes.data
        
        # If status changed, create an audit update log
        if old_status != new_status:
            update_log = ProjectUpdate(
                project_id=project.id,
                title="Status Updated",
                description=f"Project status was updated from '{old_status.value}' to '{new_status.value}' by Indrajit."
            )
            db.session.add(update_log)
            
        db.session.commit()
        flash("Project records updated successfully.", "success")
        return redirect(url_for('admin.project_detail', project_id=project.id))
        
    # Pre-populate management form
    if request.method == 'GET':
        manage_form.status.data = project.status.name
        manage_form.quotation.data = project.quotation
        manage_form.payment_status.data = project.payment_status
        manage_form.description.data = project.description
        manage_form.internal_notes.data = project.internal_notes
        
    return render_template(
        'admin/project_detail.html',
        project=project,
        manage_form=manage_form,
        chat_form=chat_form
    )

@admin.route('/project/<project_id>/chat', methods=['POST'])
@admin_required
def send_message(project_id):
    """Appends a new chat message to a project conversation thread."""
    project = db.session.get(Project, project_id)
    if not project:
        flash("Project not found.", "danger")
        return redirect(url_for('admin.dashboard'))
        
    form = AdminChatForm()
    if form.validate_on_submit():
        message = ChatMessage(
            project_id=project.id,
            sender_role='admin',
            sender_name='Indrajit Ghosh',
            content=form.content.data.strip()
        )
        db.session.add(message)
        db.session.commit()
        flash("Message sent.", "success")
    else:
        flash("Message content cannot be empty.", "warning")
        
    return redirect(url_for('admin.project_detail', project_id=project.id))

@admin.route('/change-password', methods=['GET', 'POST'])
@admin_required
def change_password():
    """Allows admin to change their password from the dashboard."""
    form = AdminChangePasswordForm()
    if form.validate_on_submit():
        current_password = form.current_password.data
        new_password = form.new_password.data
        
        if current_user.check_password(current_password):
            current_user.set_password(new_password)
            db.session.commit()
            flash("Your password has been changed successfully.", "success")
            return redirect(url_for('admin.dashboard'))
        else:
            flash("Incorrect current password. Change password failed.", "danger")
            
    return render_template('admin/change_password.html', form=form)

@admin.route('/logout')
@login_required
def logout():
    """Logs the admin user out and terminates the session."""
    logout_user()
    flash("Admin logged out. Secure session terminated.", "info")
    return redirect(url_for('main.index'))

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, FloatField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, NumberRange
from app.models import ProjectStatus

class AdminLoginForm(FlaskForm):
    """Form for admin login."""
    email = StringField('Admin Email', validators=[
        DataRequired(message="Email is required."),
        Email(message="Invalid email address.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required.")
    ])
    submit = SubmitField('Sign In')

class AdminForcePasswordChangeForm(FlaskForm):
    """Form to force password update upon first login."""
    new_password = PasswordField('New Password', validators=[
        DataRequired(message="New password is required."),
        Length(min=8, message="Password must be at least 8 characters long.")
    ])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('new_password', message="Passwords must match.")
    ])
    submit = SubmitField('Update Password')

class AdminChangePasswordForm(FlaskForm):
    """Form to change admin password from the dashboard."""
    current_password = PasswordField('Current Password', validators=[
        DataRequired(message="Current password is required.")
    ])
    new_password = PasswordField('New Password', validators=[
        DataRequired(message="New password is required."),
        Length(min=8, message="Password must be at least 8 characters long.")
    ])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('new_password', message="Passwords must match.")
    ])
    submit = SubmitField('Change Password')

class AdminRecoveryRequestForm(FlaskForm):
    """Form to request an OTP code for password recovery."""
    email = StringField('Admin Email', validators=[
        DataRequired(message="Email is required."),
        Email(message="Invalid email address.")
    ])
    submit = SubmitField('Send Verification Code')

class AdminResetPasswordForm(FlaskForm):
    """Form to reset the admin password using a valid OTP."""
    otp_code = StringField('6-Digit Verification Code', validators=[
        DataRequired(message="OTP code is required."),
        Length(min=6, max=6, message="OTP code must be exactly 6 characters.")
    ])
    new_password = PasswordField('New Password', validators=[
        DataRequired(message="New password is required."),
        Length(min=8, message="Password must be at least 8 characters long.")
    ])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('new_password', message="Passwords must match.")
    ])
    submit = SubmitField('Reset Password')

class ProjectManageForm(FlaskForm):
    """Form for updating project parameters in the Admin Dashboard."""
    status = SelectField('Project Status', choices=[(s.name, s.value) for s in ProjectStatus], validators=[
        DataRequired(message="Please select a status.")
    ])
    quotation = FloatField('Quotation Amount (INR)', validators=[
        Optional(),
        NumberRange(min=0, message="Quotation must be positive.")
    ])
    payment_status = SelectField('Payment Status', choices=[
        ('Unpaid', 'Unpaid'),
        ('Partial', 'Partial Paid'),
        ('Paid', 'Fully Paid'),
        ('Refunded', 'Refunded')
    ], validators=[
        DataRequired(message="Please select a payment status.")
    ])
    description = TextAreaField('Client Request Description (Editable)', validators=[
        DataRequired(message="Description cannot be empty.")
    ])
    internal_notes = TextAreaField('Internal Notes (Admin Only)', validators=[
        Optional()
    ])
    submit = SubmitField('Save Project Details')

class AdminChatForm(FlaskForm):
    """Form to post a message in the project conversation."""
    content = TextAreaField('Write message...', validators=[
        DataRequired(message="Message content is required.")
    ])
    submit = SubmitField('Send')

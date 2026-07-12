from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length

class CustomerLoginForm(FlaskForm):
    """Form for customer passwordless authentication initiation."""
    email = StringField('Your Registered Email', validators=[
        DataRequired(message="Email address is required."),
        Email(message="Please enter a valid email address.")
    ])
    submit = SubmitField('Send Verification Code')

class CustomerVerifyOTPForm(FlaskForm):
    """Form to submit the OTP code sent to the customer's email."""
    otp_code = StringField('6-Digit Verification Code', validators=[
        DataRequired(message="OTP is required."),
        Length(min=6, max=6, message="OTP must be exactly 6 characters.")
    ])
    submit = SubmitField('Verify & Log In')

class CustomerChatForm(FlaskForm):
    """Form for customer to send a message to Indrajit."""
    content = TextAreaField('Message', validators=[
        DataRequired(message="Message content cannot be empty.")
    ])
    submit = SubmitField('Send Message')

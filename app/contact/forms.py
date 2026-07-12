from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Email, Length, ValidationError
from flask import session

class ContactForm(FlaskForm):
    """WTForm representation of the contact submission form."""
    name = StringField('Your Name', validators=[
        DataRequired(message="Please enter your name."),
        Length(min=2, max=100, message="Name must be between 2 and 100 characters.")
    ])
    
    email = StringField('Email Address', validators=[
        DataRequired(message="Please enter your email address."),
        Email(message="Please enter a valid email address.")
    ])
    
    subject = StringField('Subject', validators=[
        DataRequired(message="Please enter a subject."),
        Length(min=3, max=150, message="Subject must be between 3 and 150 characters.")
    ])
    
    message = TextAreaField('Message', validators=[
        DataRequired(message="Please enter your message."),
        Length(min=10, max=5000, message="Message must be between 10 and 5000 characters.")
    ])
    
    captcha = IntegerField('Math Challenge', validators=[
        DataRequired(message="Please solve the math problem to prove you're human.")
    ])
    
    submit = SubmitField('Send Message')

    def validate_captcha(self, field):
        """Custom validator to check if the math captcha answer is correct."""
        correct_answer = session.get('captcha_answer')
        if correct_answer is None or field.data != correct_answer:
            raise ValidationError("Incorrect math answer. Please try again.")

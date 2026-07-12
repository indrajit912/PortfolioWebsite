from flask import render_template, flash, redirect, url_for, session, request, current_app
from app.contact import contact
from app.contact.forms import ContactForm
from app.extensions import db
from app.models import Customer, Project, ProjectStatus, ProjectUpdate
from app.services.email_service import EmailService
# Define the math captcha helper inside routes so it can be imported or reused
import random

def generate_math_captcha():
    """Generates a simple random mathematical expression and its answer."""
    operation = random.choice(['+', '-'])
    if operation == '+':
        num1 = random.randint(2, 12)
        num2 = random.randint(2, 12)
        answer = num1 + num2
    else:
        num1 = random.randint(12, 22)
        num2 = random.randint(2, 10)
        answer = num1 - num2
    
    question = f"{num1} {operation} {num2}"
    return question, answer

@contact.route('/contact', methods=['GET', 'POST'])
def contact_page():
    """Contact page handling new project submission."""
    form = ContactForm()
    
    if form.validate_on_submit():
        name = form.name.data.strip()
        email = form.email.data.strip().lower()
        subject = form.subject.data.strip()
        message_content = form.message.data.strip()
        
        try:
            # 1. Fetch or create Customer
            customer = Customer.query.filter_by(email=email).first()
            if not customer:
                customer = Customer(
                    email=email,
                    name=name
                )
                db.session.add(customer)
                db.session.flush() # Secure client ID immediately
                
            # 2. Create Project
            project = Project(
                customer_id=customer.id,
                title=subject,
                description=message_content,
                status=ProjectStatus.SUBMITTED
            )
            db.session.add(project)
            db.session.flush() # Secure project ID immediately
            
            # 3. Create initial ProjectUpdate audit history log
            update_log = ProjectUpdate(
                project_id=project.id,
                title="Project Submitted",
                description=f"Inquiry received from {name}. Initial status: Submitted."
            )
            db.session.add(update_log)
            
            # Commit all database operations
            db.session.commit()
            
            # 4. Dispatch Email Notification via Hermes API
            try:
                EmailService.send_project_notification(project)
            except Exception as mail_err:
                # Log email errors but do not crash the user flow since DB was committed successfully
                current_app = db.get_app() if hasattr(db, 'get_app') else None
                if current_app:
                    current_app.logger.error(f"Hermes email forwarding failed: {mail_err}")
            
            # Reset captcha session details
            session.pop('captcha_question', None)
            session.pop('captcha_answer', None)
            
            # Store project details in session for confirmation display
            session['last_submission_email'] = email
            session['last_submission_title'] = subject
            
            return redirect(url_for('contact.confirmation'))
            
        except Exception as e:
            db.session.rollback()
            flash("A system database error occurred. Please try again shortly.", "danger")
            
    # Regenerate captcha on fresh GET requests or if missing
    if request.method == 'GET' or 'captcha_question' not in session:
        question, answer = generate_math_captcha()
        session['captcha_question'] = question
        session['captcha_answer'] = answer
        
    return render_template(
        'contact/contact.html',
        form=form,
        captcha_question=session.get('captcha_question'),
        active_page='contact'
    )

@contact.route('/contact/confirmation')
def confirmation():
    """Displays a submission confirmation page to guide the client on tracking."""
    email = session.get('last_submission_email')
    title = session.get('last_submission_title')
    
    if not email:
        return redirect(url_for('main.index'))
        
    return render_template('contact/confirmation.html', email=email, title=title)

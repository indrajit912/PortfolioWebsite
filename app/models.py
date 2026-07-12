import enum
import uuid
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db

def generate_uuid():
    """Generates a unique string UUID for primary keys."""
    return str(uuid.uuid4())

# --- Static Data for Showcase Portfolio ---

class ShowcaseProject:
    """Represents a portfolio project item displayed in the public section."""
    def __init__(self, name, description, category, tech_stack, live_url=None, github_url=None, image_name=None):
        self.name = name
        self.description = description
        self.category = category
        self.tech_stack = tech_stack
        self.live_url = live_url
        self.github_url = github_url
        self.image_name = image_name or "placeholder.png"

class ShowcaseService:
    """Represents a professional service offered in the public section."""
    def __init__(self, title, description, icon_class, examples=None):
        self.title = title
        self.description = description
        self.icon_class = icon_class
        self.examples = examples or []

# Predefined Static Services List
SERVICES = [
    ShowcaseService(
        title="Office & Workflow Automation",
        description="Streamline repetitive tasks, automate document generation, clean messy spreadsheets, and build custom workflows that save hours of manual labor.",
        icon_class="bi-cpu",
        examples=[
            "Excel/CSV data processing pipelines",
            "PDF report automation",
            "Scheduled system scripts",
            "Email notifications & reporting"
        ]
    ),
    ShowcaseService(
        title="Custom Web Applications",
        description="Design and build full-stack web applications from scratch, tailored to your specific workflows or organizational needs.",
        icon_class="bi-window-sidebar",
        examples=[
            "Database-backed management systems",
            "Multi-user slot/booking systems",
            "Secure client portals",
            "Interactive dashboards"
        ]
    ),
    ShowcaseService(
        title="API Development & Integration",
        description="Create secure, fast RESTful APIs for programmatic integration, or connect your existing applications to third-party services.",
        icon_class="bi-link-45deg",
        examples=[
            "JSON REST APIs",
            "Custom email-sending services",
            "Stripe/payment gateway integration",
            "Webhook processors"
        ]
    ),
    ShowcaseService(
        title="Database-Driven Applications",
        description="Design clean, optimized database architectures, migration paths, and administration dashboards to securely manage your business data.",
        icon_class="bi-database",
        examples=[
            "SQLite, PostgreSQL, MySQL integration",
            "ORM mapping (SQLAlchemy)",
            "Data analytics and charts",
            "Inventory & audit logging"
        ]
    ),
    ShowcaseService(
        title="Academic & Research Tools",
        description="Develop mathematical models, custom data visualization plots, scientific tools, and specialized scripts for research projects.",
        icon_class="bi-calculator",
        examples=[
            "Data visualization dashboards",
            "Mathematical script optimization",
            "Plotting and rendering interfaces",
            "Simulation tool frontends"
        ]
    ),
    ShowcaseService(
        title="Portfolio & Brochure Websites",
        description="Build fast, clean, search-engine-optimized websites to showcase your research, academic achievements, or professional consulting practice.",
        icon_class="bi-briefcase",
        examples=[
            "Academic CV websites",
            "Freelance portfolio pages",
            "Modern landing pages",
            "SEO & speed optimization"
        ]
    )
]

# Predefined Static Featured Projects List
PROJECTS = [
    ShowcaseProject(
        name="Slotify",
        description="An intelligent washing machine slot booking system developed for residents of the Indian Statistical Institute, Bangalore, to resolve timing conflicts transparently.",
        category="Web Application & Scheduling",
        tech_stack=["Flask", "SQLite", "Bootstrap", "PythonAnywhere"],
        live_url="https://slotify.pythonanywhere.com/",
        image_name="slotify.png"
    ),
    ShowcaseProject(
        name="ExpenseWise",
        description="A sleek personal finance manager to track daily transactions, monitor budgets, categorize expenses, and visualize spending trends with interactive charts.",
        category="Finance & Data Visualization",
        tech_stack=["Flask", "SQLite", "Chart.js", "Bootstrap", "PythonAnywhere"],
        live_url="https://expensewise.pythonanywhere.com/",
        image_name="expensewise.png"
    ),
    ShowcaseProject(
        name="MindCanvas",
        description="A digital workspace and notes engine designed for quick markdown drafting, thinking visually, and organizing files in a web interface.",
        category="Productivity & Markdown",
        tech_stack=["Flask", "JavaScript (ES6)", "Markdown", "PythonAnywhere"],
        live_url="https://indrajit912.pythonanywhere.com/",
        image_name="mindcanvas.png"
    ),
    ShowcaseProject(
        name="Hermes API",
        description="A robust, simple email-sending microservice API designed to dispatch transactional and notification emails programmatically.",
        category="API Development & Microservice",
        tech_stack=["Flask", "REST API", "SMTP", "PythonAnywhere"],
        live_url="https://hermesbot.pythonanywhere.com/",
        image_name="hermes.png"
    ),
    ShowcaseProject(
        name="VaultSafe",
        description="A desktop-based secure credential locker designed with local encryption standards to store and manage accounts safely.",
        category="Desktop Security Application",
        tech_stack=["Python", "Cryptography", "Tkinter", "SQLite"],
        github_url="https://github.com/indrajit912/VaultSafe",
        image_name="vaultsafe.png"
    ),
    ShowcaseProject(
        name="Personal Academic Website",
        description="Indrajit's academic homepage hosting research articles in Mathematics, lecturing activities, detailed CV, and software projects.",
        category="Portfolio Website",
        tech_stack=["HTML5", "CSS3", "JavaScript", "GitHub Pages", "Render"],
        live_url="https://indrajitghosh.onrender.com/",
        image_name="portfolio.png"
    )
]

def get_featured_projects(limit=3):
    return PROJECTS[:limit]

def get_all_projects():
    return PROJECTS

def get_all_services():
    return SERVICES


# --- Database Models (SQLAlchemy ORM) ---

class ProjectStatus(enum.Enum):
    """Supported project statuses."""
    SUBMITTED = "Submitted"
    UNDER_REVIEW = "Under Review"
    ACCEPTED = "Accepted"
    IN_PROGRESS = "In Progress"
    WAITING_FOR_CUSTOMER = "Waiting for Customer"
    COMPLETED = "Completed"
    REJECTED = "Rejected"
    CANCELLED = "Cancelled"

class Admin(UserMixin, db.Model):
    """Model representing the system administrator."""
    __tablename__ = 'admin'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    must_change_password = db.Column(db.Boolean, default=True, nullable=False)
    
    def set_password(self, password):
        """Hashes and sets the password."""
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        """Verifies the hashed password."""
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        """Overrides Flask-Login default to prefix Admin IDs."""
        return f"admin:{self.id}"

class Customer(UserMixin, db.Model):
    """Model representing a customer client account."""
    __tablename__ = 'customer'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    projects = db.relationship('Project', back_populates='customer', cascade='all, delete-orphan')

    def get_id(self):
        """Overrides Flask-Login default to prefix Customer IDs."""
        return f"customer:{self.id}"

class Project(db.Model):
    """Model representing a custom client software project inquiry."""
    __tablename__ = 'project'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    customer_id = db.Column(db.String(36), db.ForeignKey('customer.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.Enum(ProjectStatus), default=ProjectStatus.SUBMITTED, nullable=False)
    quotation = db.Column(db.Float, nullable=True)
    payment_status = db.Column(db.String(50), default='Unpaid', nullable=False) # e.g. Unpaid, Partial, Paid, Refunded
    internal_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    customer = db.relationship('Customer', back_populates='projects')
    messages = db.relationship('ChatMessage', back_populates='project', cascade='all, delete-orphan', order_by='ChatMessage.created_at')
    updates = db.relationship('ProjectUpdate', back_populates='project', cascade='all, delete-orphan', order_by='ProjectUpdate.created_at')

class ChatMessage(db.Model):
    """Model representing a single message in a project chat thread."""
    __tablename__ = 'chat_message'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    project_id = db.Column(db.String(36), db.ForeignKey('project.id', ondelete='CASCADE'), nullable=False)
    sender_role = db.Column(db.String(20), nullable=False) # 'admin' or 'customer'
    sender_name = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    
    # Relationships
    project = db.relationship('Project', back_populates='messages')

class ProjectUpdate(db.Model):
    """Model logging chronological status/scope changes for a project."""
    __tablename__ = 'project_update'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    project_id = db.Column(db.String(36), db.ForeignKey('project.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    project = db.relationship('Project', back_populates='updates')

class OTP(db.Model):
    """Model representing one-time password security tokens."""
    __tablename__ = 'otp'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    email = db.Column(db.String(120), nullable=False, index=True)
    code = db.Column(db.String(6), nullable=False)
    purpose = db.Column(db.String(50), nullable=False) # 'admin_login', 'admin_reset', 'customer_login'
    is_used = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    
    def is_valid(self):
        """Verifies if the OTP is unused and not expired."""
        return not self.is_used and datetime.utcnow() < self.expires_at

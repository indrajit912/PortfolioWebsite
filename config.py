import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration class."""
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-this-in-production-1298471239')
    
    # Database Settings
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(BASE_DIR, 'portfolio.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Recipient for contact form submissions (Indrajit's public email)
    CONTACT_RECIPIENT = os.environ.get('CONTACT_RECIPIENT', 'indrajitghosh912@gmail.com')
    
    # Admin Credentials
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'indrajitghosh912@gmail.com')
    ADMIN_INITIAL_PASSWORD = os.environ.get('ADMIN_INITIAL_PASSWORD', 'password@123')

    # Hermes Email API configurations (Alternative custom API for sending email)
    HERMES_BASE_URL = os.environ.get('HERMES_BASE_URL', 'https://hermesbot.pythonanywhere.com')
    HERMES_API_KEY = os.environ.get('HERMES_API_KEY')
    HERMES_EMAILBOT_ID = os.environ.get('HERMES_EMAILBOT_ID')

class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = True
    TESTING = False

class TestingConfig(Config):
    """Testing environment configuration."""
    DEBUG = False
    TESTING = True
    WTF_CSRF_ENABLED = False  # Disable CSRF for unit testing
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # Use in-memory DB for tests

class ProductionConfig(Config):
    """Production environment configuration."""
    DEBUG = False
    TESTING = False
    # Ensure a secure key is used in production
    SECRET_KEY = os.environ.get('SECRET_KEY')

# Dictionary to map environment name to its config class
config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

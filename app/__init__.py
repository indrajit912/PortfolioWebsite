import os
from flask import Flask, render_template
from app.extensions import db, migrate, login_manager
from config import config_by_name

def create_app(config_name=None):
    """
    Application Factory Pattern for Flask.
    Initializes configurations, database, migrations, session logins, and registers blueprints.
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
        
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    # Import models to register with SQLAlchemy metadata for migrations
    from app.models import Admin, Customer, Project, ChatMessage, ProjectUpdate, OTP
    
    # Register user loader for Flask-Login
    register_user_loader()
    
    # Register Blueprints
    from app.main.routes import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.contact.routes import contact as contact_blueprint
    app.register_blueprint(contact_blueprint)
    
    from app.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint)
    
    from app.portal import portal as portal_blueprint
    app.register_blueprint(portal_blueprint)
    
    # Register Error Handlers
    register_error_handlers(app)
    
    # Inject common layout variables to all templates dynamically from config
    @app.context_processor
    def inject_global_vars():
        return {
            'author_name': 'Indrajit Ghosh',
            'author_designation': 'Institute Postdoctoral Fellow',
            'author_affiliation': 'Indian Institute of Technology (IIT) Kanpur',
            'author_email': app.config.get('CONTACT_RECIPIENT', 'indrajitghosh912@gmail.com'),
            'author_github': 'https://github.com/indrajit912',
            'author_homepage': 'https://indrajitghosh.onrender.com',
            'current_year': 2026
        }
        
    # Register custom CLI commands
    @app.cli.command("seed-db")
    def seed_db_command():
        """Seeds the database with default Admin."""
        seed_admin_user(app)
        print("Database seeding completed.")

    # Seed initial Admin in application context if tables exist
    with app.app_context():
        seed_admin_user(app)
        
    return app

def register_user_loader():
    """Defines user loading logic for Admin and Customer."""
    from app.models import Admin, Customer
    
    @login_manager.user_loader
    def load_user(user_id):
        if not user_id:
            return None
        try:
            if user_id.startswith('admin:'):
                admin_uuid = user_id.split(':', 1)[1]
                return db.session.get(Admin, admin_uuid)
            elif user_id.startswith('customer:'):
                customer_uuid = user_id.split(':', 1)[1]
                return db.session.get(Customer, customer_uuid)
        except Exception:
            return None
        return None

def seed_admin_user(app):
    """Creates the default administrator account if it does not already exist."""
    from app.models import Admin
    from sqlalchemy import inspect
    from sqlalchemy.exc import OperationalError, ProgrammingError
    
    admin_email = app.config.get('ADMIN_EMAIL')
    initial_password = app.config.get('ADMIN_INITIAL_PASSWORD')
    
    try:
        # Check if the database and the 'admin' table exist before querying
        inspector = inspect(db.engine)
        if not inspector.has_table('admin'):
            app.logger.info("Admin table does not exist. Skipping database seeding.")
            return
            
        # Check if any Admin exists or if the default admin email is registered
        admin_exists = Admin.query.filter_by(email=admin_email).first()
        if not admin_exists:
            admin = Admin(
                email=admin_email,
                must_change_password=True
            )
            admin.set_password(initial_password)
            db.session.add(admin)
            db.session.commit()
            app.logger.info(f"Database seeded with default Admin: {admin_email}")
    except (OperationalError, ProgrammingError) as e:
        # Catch errors if tables are not created yet (e.g. during migrations)
        app.logger.warning("Database seeding skipped (tables may not exist yet or database is not initialized).")
    except Exception as e:
        app.logger.error(f"Unexpected error during database seeding: {e}")

def register_error_handlers(app):
    """Registers standard HTTP error handlers to render user-friendly pages."""
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404
        
    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

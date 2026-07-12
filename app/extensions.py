from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

# Instantiate extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

# Configure login manager
login_manager.login_view = 'main.index'
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"

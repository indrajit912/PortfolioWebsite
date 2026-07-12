from flask import Blueprint

# Initialize admin blueprint
admin = Blueprint('admin', __name__, url_prefix='/admin')

# Import routes to register them with the blueprint
from app.admin import routes

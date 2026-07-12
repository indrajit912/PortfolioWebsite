from flask import Blueprint

# Initialize portal blueprint
portal = Blueprint('portal', __name__, url_prefix='/portal')

# Import routes to register them with the blueprint
from app.portal import routes

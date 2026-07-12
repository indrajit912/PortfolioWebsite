from flask import render_template
from app.main import main
from app.models import get_featured_projects, get_all_projects, get_all_services

@main.route('/')
def index():
    """Renders the Home page with featured projects and service summaries."""
    featured_projects = get_featured_projects(limit=3)
    services = get_all_services()[:3]  # Show top 3 service summaries
    return render_template('main/index.html', 
                           featured_projects=featured_projects, 
                           services=services,
                           active_page='home')

@main.route('/about')
def about():
    """Renders the About page detailing academic background and research."""
    return render_template('main/about.html', 
                           active_page='about')

@main.route('/services')
def services():
    """Renders the detailed Services page."""
    all_services = get_all_services()
    return render_template('main/services.html', 
                           services=all_services, 
                           active_page='services')

@main.route('/portfolio')
def portfolio():
    """Renders the Portfolio page showing all showcase projects."""
    all_projects = get_all_projects()
    return render_template('main/portfolio.html', 
                           projects=all_projects, 
                           active_page='portfolio')

"""
Mount sub-blueprints so URLs are grouped: /api/auth/*, /api/dashboard/*, /api/admin/*.
"""
from flask import Blueprint

from app.api.routes_auth import auth_bp
from app.api.routes_dashboard import dashboard_bp
from app.api.routes_admin import admin_bp

api_bp = Blueprint("api", __name__)
api_bp.register_blueprint(auth_bp, url_prefix="/auth")
api_bp.register_blueprint(dashboard_bp, url_prefix="/dashboard")
api_bp.register_blueprint(admin_bp, url_prefix="/admin")


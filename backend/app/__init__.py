"""
Flask application factory: wires CORS, DB session, and the single API blueprint.

Presentation note: all REST routes live under /api (see app.api.routes); the React app
uses VITE_API_BASE (default http://127.0.0.1:5000/api) and sends Bearer JWT on protected calls.
"""
from flask import Flask, Response
from flask_cors import CORS

from app.core.config import settings
from app.db.session import init_engine_and_session
from app.db.models_agent_runs import AgentRun  # ensure model is registered
from app.api.routes import api_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False
    # Dev-safe CORS (local demo): allow frontend on any origin.
    # This avoids "Failed to fetch" issues from origin/port differences.
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=False)

    init_engine_and_session(settings.DATABASE_URL)
    # Single mount point: auth + dashboard + admin routes (see app.api.routes).
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.get("/")
    def _root_info():
        # Avoid blank-page confusion: this server is not the React UI.
        html = (
            "<!doctype html><html><head><meta charset='utf-8'><title>API</title></head><body style='font-family:system-ui;padding:24px'>"
            "<h1>DNA Risk Dashboard — API</h1>"
            "<p>This port serves <strong>JSON only</strong> under <code>/api</code>.</p>"
            "<p>Open the <strong>frontend</strong> instead: in <code>frontend/</code> run <code>npm run dev</code>, "
            "then use the URL Vite prints (usually <code>http://localhost:5173</code>).</p>"
            "</body></html>"
        )
        return Response(html, mimetype="text/html; charset=utf-8")

    return app


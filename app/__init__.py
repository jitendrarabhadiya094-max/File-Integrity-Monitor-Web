import os

from flask import Flask
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect


csrf = CSRFProtect()


def create_app():

    load_dotenv()

    app = Flask(__name__)

    secret_key = os.getenv("SECRET_KEY")

    if not secret_key:
        raise RuntimeError(
            "SECRET_KEY is missing. Please configure it in the .env file."
        )

    app.config["SECRET_KEY"] = secret_key

    # Session Cookie Security
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    # Enable CSRF Protection
    csrf.init_app(app)

    # HTTP Security Headers
    @app.after_request
    def add_security_headers(response):

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"

        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )

        # Content Security Policy
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'"
        )

        return response

    from app.routes.dashboard import dashboard_bp
    from app.routes.activity_logs import activity_logs_bp
    from app.routes.scan_history import scan_history_bp
    from app.routes.reports import reports_bp
    from app.routes.file_monitoring import file_monitoring_bp
    from app.routes.settings import settings_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(activity_logs_bp)
    app.register_blueprint(scan_history_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(file_monitoring_bp)
    app.register_blueprint(settings_bp)

    return app

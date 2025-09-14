"""
SmartCloudOps AI - Flask Application Factory
Phase 2C Week 1: Performance & Scaling - Application Factory Pattern
Refactored for modularity and maintainability
"""

from flask import Flask

from .blueprints import register_all_blueprints, register_error_handlers
from .config import configure_app
from .extensions import (
    init_anomaly_detector,
    init_cors,
    init_enhanced_logging,
    init_mlops_service,
    init_opentelemetry,
    init_performance_monitoring,
    init_performance_optimization,
    init_slo_monitoring,
)

# Import modular components
from .logging_config import setup_logging

# Initialize logging
logger = setup_logging()


def create_app(config=None) -> Flask:
    """
    Application factory pattern for Flask app creation
    Separates concerns and makes testing easier
    """
    app = Flask(__name__)

    # Load configuration
    if config:
        app.config.from_object(config)
    else:
        configure_app(app)

    # Initialize authentication manager with proper secrets
    from .config import get_config

    app_config = get_config()
    # Set the global auth_manager with proper secrets
    import app.auth

    from .auth import AuthManager

    app.auth.auth_manager = AuthManager(secret_key=app_config.JWT_SECRET_KEY)

    # Initialize extensions
    init_cors(app)

    # Initialize observability components
    init_enhanced_logging(app)
    init_opentelemetry(app)
    init_slo_monitoring(app)

    # Initialize performance components
    init_performance_optimization(app)
    init_performance_monitoring(app)

    # Initialize request counter for testing
    app.request_count = 0

    # Initialize ML components
    init_anomaly_detector(app)
    init_mlops_service(app)

    # Register all blueprints and error handlers
    register_all_blueprints(app)
    register_error_handlers(app)

    # Add request/response handlers after everything is set up
    @app.before_request
    def increment_request_count():
        app.request_count += 1

    @app.after_request
    def add_security_headers(response):
        """Add security headers to all responses"""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
        response.headers["Content-Security-Policy"] = "default-src 'self'"

        # Add CORS headers if not already set
        if "Access-Control-Allow-Methods" not in response.headers:
            response.headers["Access-Control-Allow-Methods"] = (
                "GET, POST, PUT, DELETE, OPTIONS"
            )
        if "Access-Control-Allow-Headers" not in response.headers:
            response.headers["Access-Control-Allow-Headers"] = (
                "Content-Type, Authorization, X-Requested-With"
            )

        return response

    return app

#!/usr/bin/env python3
"""
Blueprint Registration Module
Handles registration of all Flask blueprints
"""

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask

logger = logging.getLogger(__name__)


def register_core_blueprints(app: "Flask"):
    """Register core application blueprints."""
    try:
        # Import core blueprints that exist
        from .api.core import core_bp
        from .auth_routes import auth_bp

        app.register_blueprint(core_bp)
        app.register_blueprint(auth_bp)

        logger.info("✅ Core blueprints registered")
    except Exception as e:
        logger.error(f"Core blueprint registration failed: {e}")


def register_optional_blueprints(app: "Flask"):
    """Register optional feature blueprints."""
    try:
        # Import optional blueprints
        from .api.anomalies import anomalies_bp
        from .api.chatops import chatops_bp
        from .api.feedback import feedback_bp
        from .api.ml import ml_bp
        from .api.mlops import mlops_bp
        from .api.performance import performance_bp
        from .api.remediation import remediation_bp
        from .api.slos import slos_bp

        blueprints = [
            (anomalies_bp, "anomalies"),
            (chatops_bp, "chatops"),
            (feedback_bp, "feedback"),
            (ml_bp, "ml"),
            (mlops_bp, "mlops"),
            (performance_bp, "performance"),
            (remediation_bp, "remediation"),
            (slos_bp, "slos"),
        ]

        for blueprint, name in blueprints:
            try:
                app.register_blueprint(blueprint)
            except Exception as e:
                logger.warning(f"Failed to register {name} blueprint: {e}")

        logger.info("✅ Optional blueprints registered")
    except Exception as e:
        logger.warning(f"Optional blueprint registration partially failed: {e}")


def register_chatops_blueprint(app: "Flask"):
    """Register ChatOps blueprint if available."""
    try:
        from .chatops_module import chatops_bp

        app.register_blueprint(chatops_bp)
        logger.info("✅ ChatOps blueprint registered")
    except Exception as e:
        logger.warning(f"ChatOps blueprint registration failed: {e}")


def register_all_blueprints(app: "Flask"):
    """Register all application blueprints."""
    register_core_blueprints(app)
    register_optional_blueprints(app)
    register_chatops_blueprint(app)
    logger.info("✅ All blueprints registered")


def register_error_handlers(app):
    """Register application error handlers."""
    try:

        @app.errorhandler(400)
        def bad_request(error):
            return {"error": "Bad Request", "message": str(error)}, 400

        @app.errorhandler(401)
        def unauthorized(error):
            return {"error": "Unauthorized", "message": str(error)}, 401

        @app.errorhandler(403)
        def forbidden(error):
            return {"error": "Forbidden", "message": str(error)}, 403

        @app.errorhandler(404)
        def not_found(error):
            return {"error": "Not Found", "message": str(error)}, 404

        @app.errorhandler(500)
        def internal_error(error):
            logger.error(f"Internal server error: {error}")
            return {
                "error": "Internal Server Error",
                "message": "An unexpected error occurred",
            }, 500

        logger.info("✅ Error handlers registered")
    except Exception as e:
        logger.warning(f"Error handler registration failed: {e}")

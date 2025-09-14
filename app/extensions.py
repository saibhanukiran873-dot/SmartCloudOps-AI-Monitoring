#!/usr/bin/env python3
"""
Application Extensions Module
Handles initialization of various Flask extensions and services
"""

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask

logger = logging.getLogger(__name__)


def init_cors(app: "Flask"):
    """Initialize CORS configuration."""
    try:
        from flask_cors import CORS

        CORS(
            app, origins=["http://localhost:3000", "https://smartcloudops.netlify.app"]
        )
        logger.info("✅ CORS initialized")
    except Exception as e:
        logger.warning(f"CORS initialization failed: {e}")


def init_enhanced_logging(app: "Flask"):
    """Initialize enhanced logging (disabled for refactoring phase)."""
    logger.info("Enhanced logging disabled for refactoring phase")


def init_opentelemetry(app: "Flask"):
    """Initialize OpenTelemetry monitoring (simplified)."""
    try:
        from .observability.opentelemetry_config import setup_opentelemetry

        setup_opentelemetry(app)
        logger.info("✅ OpenTelemetry enabled")
    except Exception as e:
        logger.warning(f"OpenTelemetry initialization failed: {e}")


def init_slo_monitoring(app: "Flask"):
    """Initialize SLO monitoring (placeholder for future implementation)."""
    logger.info("SLO monitoring placeholder - not implemented yet")


def init_performance_optimization(app: "Flask"):
    """Initialize performance optimization (simplified)."""
    logger.info("✅ Performance optimization placeholder - basic features enabled")


def init_performance_monitoring(app: "Flask"):
    """Initialize performance monitoring."""
    try:
        from .monitoring.metrics import init_metrics

        init_metrics(app)
        logger.info("✅ Performance monitoring enabled")
    except Exception as e:
        logger.warning(f"Performance monitoring initialization failed: {e}")


def init_mlops_service(app: "Flask"):
    """Initialize MLOps services (placeholder for future implementation)."""
    logger.info("MLOps service placeholder - basic features available")


def init_anomaly_detector(app: "Flask"):
    """Initialize anomaly detector."""
    try:
        from ml_models.anomaly_detector import AnomalyDetector

        app.anomaly_detector = AnomalyDetector()
        logger.info("✅ Anomaly detector initialized")
    except Exception as e:
        logger.warning(f"Anomaly detector initialization failed: {e}")
        app.anomaly_detector = None

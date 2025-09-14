#!/usr/bin/env python3
"""
Configuration module for Smart CloudOps AI - Production Ready Configuration Management.
"""

import logging
import os
import secrets
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def get_secret(key: str, default: str = "") -> str:
    """Get secret from environment variables with validation."""
    return os.getenv(key, default)


class ConfigValidationError(Exception):
    """Custom exception for configuration validation errors."""


class Config:
    """Base configuration class with comprehensive validation."""

    # Basic app configuration
    APP_NAME: str = "Smart CloudOps AI"
    VERSION: str = "3.1.0"
    DEBUG: bool = False

    # Security configuration
    SECRET_KEY: str = get_secret("SECRET_KEY", "")
    JWT_SECRET_KEY: str = get_secret("JWT_SECRET_KEY", "")
    JWT_ACCESS_TOKEN_EXPIRY_HOURS: int = 24
    JWT_REFRESH_TOKEN_EXPIRY_DAYS: int = 7
    BCRYPT_COST_FACTOR: int = 12
    MAX_LOGIN_ATTEMPTS: int = 5
    LOCKOUT_DURATION_MINUTES: int = 15

    # CORS configuration
    CORS_ORIGINS: List[str] = []
    CORS_SUPPORTS_CREDENTIALS: bool = True

    # Database configuration
    DATABASE_URL: str = get_secret("DATABASE_URL", "")
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 30
    DATABASE_POOL_TIMEOUT: int = 30
    DATABASE_POOL_RECYCLE: int = 3600

    # Redis configuration
    REDIS_HOST: str = get_secret("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(get_secret("REDIS_PORT", "6379"))
    REDIS_DB: int = int(get_secret("REDIS_DB", "0"))
    REDIS_PASSWORD: str = get_secret("REDIS_PASSWORD", "")

    # Monitoring configuration
    PROMETHEUS_ENABLED: bool = True
    METRICS_PORT: int = 9090

    # AI/ML configuration
    AI_PROVIDER: str = "auto"
    OPENAI_API_KEY: str = get_secret("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    OPENAI_MAX_TOKENS: int = 500
    OPENAI_TEMPERATURE: float = 0.3
    GEMINI_API_KEY: str = get_secret("GEMINI_API_KEY", "")

    # Logging configuration
    LOG_LEVEL: str = get_secret("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = get_secret("LOG_FORMAT", "json")
    LOG_FILE: str = get_secret("LOG_FILE", "logs/app.log")

    # Performance configuration
    WORKER_PROCESSES: int = int(get_secret("WORKER_PROCESSES", "4"))
    WORKER_THREADS: int = int(get_secret("WORKER_THREADS", "2"))
    REQUEST_TIMEOUT: int = int(get_secret("REQUEST_TIMEOUT", "30"))

    def __init__(self):
        """Initialize configuration with validation."""
        self.validate_config()

    def validate_config(self):
        """Validate critical configuration values."""
        # Generate SECRET_KEY if not provided
        if not self.SECRET_KEY:
            self.SECRET_KEY = secrets.token_hex(32)
            print(
                "WARNING: Using auto-generated SECRET_KEY. "
                "Set SECRET_KEY environment variable for production."
            )

        # Generate JWT_SECRET_KEY if not provided
        if not self.JWT_SECRET_KEY:
            self.JWT_SECRET_KEY = secrets.token_hex(32)
            print(
                "WARNING: Using auto-generated JWT_SECRET_KEY. "
                "Set JWT_SECRET_KEY environment variable for production."
            )

        # Validate database URL
        if not self.DATABASE_URL:
            self.DATABASE_URL = "sqlite:///smartcloudops.db"  # Default for development
            print(
                "WARNING: Using default DATABASE_URL. "
                "Set DATABASE_URL environment variable for production."
            )

        # Validate AI provider configuration
        if self.AI_PROVIDER == "openai" and not self.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY not set when AI_PROVIDER is 'openai'")
        elif self.AI_PROVIDER == "gemini" and not self.GEMINI_API_KEY:
            logger.warning("GEMINI_API_KEY not set when AI_PROVIDER is 'gemini'")

    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration as dictionary."""
        return {
            "url": self.DATABASE_URL,
            "pool_size": self.DATABASE_POOL_SIZE,
            "max_overflow": self.DATABASE_MAX_OVERFLOW,
            "pool_timeout": self.DATABASE_POOL_TIMEOUT,
            "pool_recycle": self.DATABASE_POOL_RECYCLE,
        }

    def get_redis_config(self) -> Dict[str, Any]:
        """Get Redis configuration as dictionary."""
        return {
            "host": self.REDIS_HOST,
            "port": self.REDIS_PORT,
            "db": self.REDIS_DB,
            "password": self.REDIS_PASSWORD,
        }

    def get_ai_config(self) -> Dict[str, Any]:
        """Get AI configuration as dictionary."""
        return {
            "provider": self.AI_PROVIDER,
            "openai_api_key": self.OPENAI_API_KEY,
            "openai_model": self.OPENAI_MODEL,
            "openai_max_tokens": self.OPENAI_MAX_TOKENS,
            "openai_temperature": self.OPENAI_TEMPERATURE,
            "gemini_api_key": self.GEMINI_API_KEY,
        }


def get_config() -> Config:
    """Get application configuration instance."""
    return Config()


# Environment-specific configurations
class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True
    LOG_LEVEL = "DEBUG"


class TestConfig(Config):
    """Testing configuration."""

    DEBUG = True
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"
    SECRET_KEY = "test-secret-key"
    JWT_SECRET_KEY = "test-jwt-secret-key"


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False
    LOG_LEVEL = "WARNING"


# Configuration factory
def get_config_by_env(env: str = None) -> Config:
    """Get configuration based on environment."""
    if env is None:
        env = os.getenv("FLASK_ENV", "development")

    config_map = {
        "development": DevelopmentConfig,
        "testing": TestConfig,
        "production": ProductionConfig,
    }

    config_class = config_map.get(env, DevelopmentConfig)
    return config_class()


def configure_app(app):
    """
    Configure Flask application with environment variables and defaults.

    Args:
        app: Flask application instance
    """
    config = get_config()
    app.config["SECRET_KEY"] = config.SECRET_KEY
    app.config["FLASK_ENV"] = os.getenv("FLASK_ENV", "development")


def get_cors_origins():
    """Get CORS allowed origins from environment or defaults."""
    origins_env = os.getenv("CORS_ORIGINS")
    if origins_env:
        return [origin.strip() for origin in origins_env.split(",")]
    return ["http://localhost:3000", "https://smartcloudops.netlify.app"]


def get_cors_config():
    """Get CORS configuration dictionary."""
    return {
        "origins": get_cors_origins(),
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
        "expose_headers": ["Content-Type", "X-Total-Count"],
        "supports_credentials": True,
    }

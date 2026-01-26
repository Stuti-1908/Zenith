"""Logging configuration for Sovereign Neural Fabric"""

import sys
from pathlib import Path
from loguru import logger
from sovereign_neural_fabric.core.config import settings


def setup_logging():
    """
    Configure logging for Sovereign Neural Fabric with audit trail
    """
    # Remove default logger
    logger.remove()
    
    # Console logging
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True,
    )
    
    # Ensure logs directory exists
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    
    # Application logs
    logger.add(
        settings.logs_dir / "snf_app_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="30 days",
        compression="zip",
        level=settings.log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} | {message}",
    )
    
    # Audit trail logs (critical for compliance)
    if settings.audit_trail_enabled:
        logger.add(
            settings.logs_dir / "audit_trail_{time:YYYY-MM-DD}.log",
            rotation="00:00",
            retention="2555 days",  # 7 years for legal compliance
            compression="zip",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss.SSS} | AUDIT | {extra[user]|SYSTEM} | {extra[action]|N/A} | {message}",
            filter=lambda record: "audit" in record["extra"],
        )
    
    # Error logs
    logger.add(
        settings.logs_dir / "errors_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="90 days",
        compression="zip",
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}\n{exception}",
    )
    
    return logger


def get_logger(name: str = None):
    """
    Get a logger instance
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Logger instance
    """
    if name:
        return logger.bind(name=name)
    return logger


def audit_log(user: str, action: str, details: str, **kwargs):
    """
    Log an audit trail entry
    
    Args:
        user: User performing the action
        action: Action being performed
        details: Details of the action
        **kwargs: Additional metadata
    """
    logger.bind(audit=True, user=user, action=action, **kwargs).info(
        f"{action}: {details}"
    )


# Initialize logging on module import
setup_logging()

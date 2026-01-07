"""
Logging utility for the Car Recognition system
"""
import logging
import logging.handlers
import os
from pathlib import Path
from src.config import LOGS_DIR, LOG_LEVEL, LOG_FORMAT

# Check if in production
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

def setup_logger(name: str) -> logging.Logger:
    """
    Setup a logger instance with both file and console handlers
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Use production log level if in production
    if ENVIRONMENT == "production":
        logger.setLevel(logging.WARNING)  # Less verbose in production
    else:
        logger.setLevel(LOG_LEVEL)
    
    # Create formatter
    formatter = logging.Formatter(LOG_FORMAT)
    
    # Console handler (only in development)
    if ENVIRONMENT != "production":
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if ENVIRONMENT == "production":
        log_file = LOGS_DIR / "production.log"
    else:
        log_file = LOGS_DIR / f"{name.replace('.', '_')}.log"
    
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger

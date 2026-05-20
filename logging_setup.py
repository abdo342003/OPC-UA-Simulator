"""
Structured logging configuration for OPC UA simulation system
Provides centralized logging with file rotation, JSON formatting, and console output
"""

import logging
import logging.config
import json
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
from pythonjsonlogger import jsonlogger  # pip install python-json-logger

try:
    from config import logging_config
except ImportError:
    logging_config = None


class StructuredFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional context"""

    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)
        
        # Add custom fields
        log_record['timestamp'] = datetime.utcnow().isoformat()
        log_record['level'] = record.levelname
        log_record['module'] = record.module
        log_record['function'] = record.funcName
        log_record['line'] = record.lineno
        
        if hasattr(record, 'component'):
            log_record['component'] = record.component


def setup_logging(
    name: str = "opc-ua-simulation",
    level: str = "INFO",
    log_file: Optional[str] = None,
    json_output: bool = False,
    console_output: bool = True,
) -> logging.Logger:
    """
    Configure logging for the application
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (if None, logs to console only)
        json_output: Use JSON format for file logs
        console_output: Also output to console
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    # Remove existing handlers
    logger.handlers = []
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        log_dir = Path(log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        if json_output:
            from logging.handlers import RotatingFileHandler
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=10_485_760,  # 10MB
                backupCount=5
            )
            file_handler.setFormatter(StructuredFormatter())
        else:
            from logging.handlers import RotatingFileHandler
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=10_485_760,  # 10MB
                backupCount=5
            )
            file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
    
    return logger


class LogContext:
    """Context manager for adding temporary logging context"""
    
    def __init__(self, logger: logging.Logger, **context):
        self.logger = logger
        self.context = context
    
    def __enter__(self):
        for key, value in self.context.items():
            self.logger = logging.LoggerAdapter(self.logger, {key: value})
        return self.logger
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


# Module-level logger
logger = setup_logging(
    name="opc-ua-simulation",
    level=logging_config.level if logging_config else "INFO",
    log_file=logging_config.file_path if logging_config else None,
    json_output=False,
    console_output=True,
)


def get_logger(name: str) -> logging.Logger:
    """Get a logger for a specific module"""
    return logging.getLogger(f"opc-ua-simulation.{name}")


def log_metrics(logger_instance: logging.Logger, metrics: dict):
    """Log metrics in structured format"""
    logger_instance.info(f"Metrics: {json.dumps(metrics)}")


def log_performance(logger_instance: logging.Logger, operation: str, duration_ms: float):
    """Log performance metrics"""
    logger_instance.info(f"Performance: {operation} completed in {duration_ms:.2f}ms")


if __name__ == "__main__":
    # Test logging
    test_logger = get_logger("test")
    test_logger.debug("Debug message")
    test_logger.info("Info message")
    test_logger.warning("Warning message")
    test_logger.error("Error message")
    test_logger.critical("Critical message")
    
    # Log metrics
    metrics = {
        "messages_processed": 1000,
        "errors": 5,
        "duration_ms": 1234.56
    }
    log_metrics(test_logger, metrics)

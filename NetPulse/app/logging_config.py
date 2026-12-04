"""
Structured logging configuration for NetPulse.
Integrates Python logging with structlog for JSON output.
"""
import logging
import logging.config
import structlog
from logging.handlers import RotatingFileHandler
from typing import Any


class RedactionProcessor:
    """Processor to redact sensitive fields from logs."""
    
    # List of field names to redact
    SENSITIVE_FIELDS = {
        "password",
        "token",
        "secret",
        "api_key",
        "credential",
        "auth",
        "Authorization",
        "X-API-Key",
        "X-Request-ID-Secret",
    }
    
    def __call__(self, logger, name, event_dict):
        """Redact sensitive fields."""
        for key, value in list(event_dict.items()):
            if any(sensitive in key.lower() for sensitive in self.SENSITIVE_FIELDS):
                event_dict[key] = "[REDACTED]"
            elif isinstance(value, dict):
                for sub_key in list(value.keys()):
                    if any(sensitive in sub_key.lower() for sensitive in self.SENSITIVE_FIELDS):
                        value[sub_key] = "[REDACTED]"
        return event_dict


# Configure Python logging
def configure_logging():
    """Configure Python logging and structlog for JSON events."""
    
    # Configure Python standard logging
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": structlog.stdlib.ProcessorFormatter,
                "processor": structlog.processors.JSONRenderer(),
                "foreign_pre_chain": [
                    structlog.stdlib.add_log_level,
                    structlog.stdlib.add_logger_name,
                ],
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "json",
                "level": "INFO",
            },
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "formatter": "json",
                "filename": "netpulse.log",
                "maxBytes": 10485760,  # 10 MB
                "backupCount": 3,
                "level": "INFO",
            },
        },
        "loggers": {
            "app": {
                "handlers": ["console", "file"],
                "level": "INFO",
                "propagate": False,
            },
        },
    })
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.add_log_level,
            structlog.stdlib.add_logger_name,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            # Apply redaction processor
            RedactionProcessor(),
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "app"):
    """Get a configured logger instance."""
    return structlog.get_logger(name)

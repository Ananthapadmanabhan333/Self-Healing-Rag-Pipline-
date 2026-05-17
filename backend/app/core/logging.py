import json
import logging
import sys
import time
from datetime import datetime
from typing import Any, Dict


class JSONFormatter(logging.Formatter):
    """
    Custom formatter to output log messages as standard structured JSON strings.
    """
    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcfromtimestamp(record.created).isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "line": record.lineno,
        }
        
        # Capture trace/span context if present in extra parameters
        if hasattr(record, "trace_id"):
            log_data["trace_id"] = record.trace_id
        if hasattr(record, "span_id"):
            log_data["span_id"] = record.span_id
            
        # Capture any custom dictionary parameters passed as "extra"
        if isinstance(record.args, dict):
            log_data["context"] = record.args
        elif record.args:
            log_data["context"] = str(record.args)
            
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
            
        return json.dumps(log_data)


def setup_structured_logging(level: str = "INFO") -> logging.Logger:
    """
    Sets up system-wide root logging configuration to output to stdout in JSON format.
    """
    root_logger = logging.getLogger()
    
    # Remove default handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
        
    log_level = getattr(logging, level.upper(), logging.INFO)
    root_logger.setLevel(log_level)
    
    # Stream Handler
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(JSONFormatter())
    stream_handler.setLevel(log_level)
    
    root_logger.addHandler(stream_handler)
    
    # Silence extremely chatty third-party loggers
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("qdrant_client").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    
    logger = logging.getLogger("self_healing_rag")
    logger.info("Structured JSON logging initialized successfully.")
    
    return logger


# Global logger instance
logger = setup_structured_logging()

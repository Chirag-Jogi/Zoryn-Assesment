import logging
import sys
from pathlib import Path

# Log format
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Ensure log directory exists
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

def setup_logging():
    """
    Configure global logging settings.
    Logs to both the console and a file for persistent records.
    """
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logger.addHandler(console_handler)

    # File Handler (Writing to logs/app.log)
    file_handler = logging.FileHandler("logs/app.log")
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logger.addHandler(file_handler)

    logging.info("Logging initialized successfully.")

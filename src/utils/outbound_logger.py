import time
import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Dict, Any
import requests


ROOT_DIR = Path(__file__).resolve().parent.parent.parent
LOG_DIR = ROOT_DIR/"logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR/"outbound_visits.log"

# thread-safe rotating file and console logger
logger = logging.getLogger("application_logger")
logger.setLevel(logging.INFO)

if not logger.handlers:
    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
        # Rotate file when it hits 5 MB, retain up to 3 archive files
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

def visit_outbound_page(url: str, timeout: int = 10) -> Dict[str, Any]:
    """
    Visits an outbound target webpage, records the exact visit timestamp
    and duration, logs the result to file, and returns structured metrics.
    """
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    start_time = time.perf_counter()
    status_code = None
    response_size = 0
    error_message = None

    try:
        # User-Agent header prevents some web servers from rejecting requests
        headers = {"User-Agent": "Flask-Outbound-Profiler/1.0"}
        response = requests.get(url, headers=headers, timeout=timeout)
        status_code = response.status_code
        response_size = len(response.content)
    except requests.exceptions.Timeout:
        status_code = 408
        error_message = "Request Timed Out"
    except requests.exceptions.ConnectionError:
        status_code = 502
        error_message = "Connection / DNS Resolution Failed"
    except requests.exceptions.RequestException as e:
        status_code = 500
        error_message = str(e)
    finally:
        # Calculate duration in milliseconds
        duration_ms = (time.perf_counter() - start_time) * 1000

    # Format the URL to be exactly 30 characters (padded if short, truncated if long)
    padded_url = f"{url:<30.30}"

    if error_message:
        log_msg = (
            f"OUTBOUND VISIT FAILED | URL: {padded_url} | "
            f"STATUS: {status_code:<3} ({error_message}) | "
            f"DURATION: {duration_ms:>7.2f} ms"
        )
        logger.error(log_msg)
    else:
        log_msg = (
            f"OUTBOUND VISIT SUCCESS | URL: {padded_url} | "
            f"STATUS: {status_code:<3} | "
            f"DURATION: {duration_ms:>7.2f} ms | "
            f"SIZE: {response_size:>6} bytes"
        )
        logger.info(log_msg)


    return {
        "url": url,
        "timestamp": timestamp,
        "duration_ms": round(duration_ms, 2),
        "status_code": status_code,
        "size_bytes": response_size,
        "error": error_message
    }






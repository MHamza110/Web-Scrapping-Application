import re
from urllib.parse import urlparse

from pydantic import field_validator, ValidationError

ALLOWED_SCHEMES = {"http", "https"}
_FILENAME_SAFE = re.compile(r"[^A-Za-z0-9._-]")


def validate_url(url: str) -> str:
    if not url or not isinstance(url, str):
        raise ValueError("URL is required")
    parsed = urlparse(url if "://" in url else f"http://{url}")
    if parsed.scheme not in ALLOWED_SCHEMES:
        raise ValueError("Only http and https URLs are allowed")
    if not parsed.netloc:
        raise ValueError("Invalid URL: no host")
    return parsed.geturl()


def domain_from_url(url: str) -> str:
    parsed = urlparse(url if "://" in url else f"http://{url}")
    host = (parsed.hostname or parsed.netloc).lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def safe_filename(domain: str) -> str:
    cleaned = _FILENAME_SAFE.sub("_", domain).strip("._-")
    return cleaned[:80] if cleaned else "site"


def sanitize_for_path_component(name: str) -> str:
    cleaned = _FILENAME_SAFE.sub("_", name).strip("._")
    if not cleaned:
        cleaned = "file"
    return cleaned


def is_safe_data_filename(filename: str) -> bool:
    if not filename or not isinstance(filename, str):
        return False
    if "/" in filename or "\\" in filename or ".." in filename:
        return False
    if not filename.endswith(".csv"):
        return False
    if any(c in filename for c in ("\x00",)):
        return False
    return True

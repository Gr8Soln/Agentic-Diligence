import re
from datetime import datetime


def slugify(text: str, max_len: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:max_len] or "untitled"


def timestamp_tag() -> str:
    """Return a compact ISO-8601 timestamp for use in filenames."""
    return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

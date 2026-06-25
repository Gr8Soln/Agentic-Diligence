"""
String-formatting helpers shared across the codebase.
"""

import re
from datetime import datetime


def slugify(text: str, max_len: int = 60) -> str:
    """
    Convert arbitrary text into a safe filesystem slug.

    Strips non-alphanumeric characters, collapses runs of hyphens, and
    truncates to *max_len* characters.

    Parameters
    ----------
    text : str
        Input string (e.g. a company name or topic).
    max_len : int
        Maximum length of the returned slug (default 60).

    Returns
    -------
    str
        Lowercase slug, e.g. ``"acme-corp-ai"``.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:max_len] or "untitled"


def timestamp_tag() -> str:
    """Return a compact ISO-8601 timestamp for use in filenames."""
    return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

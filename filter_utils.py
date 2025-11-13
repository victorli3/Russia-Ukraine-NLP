# filter_utils.py
from typing import Iterable
from filters import RE_PREFILTER

# Optional: keeps recall high by letting fully quoted lines through
QUOTE_CHARS = ('"', '“', '”', '‘', '’')

def _iter_patterns(pref) -> Iterable:
    """Normalize RE_PREFILTER into an iterable of compiled regex patterns."""
    # If it's a dict of patterns (your current filters.py), return its values
    if isinstance(pref, dict):
        return list(pref.values())
    # Otherwise assume it's a single compiled regex
    return [pref]

# Normalize once at import
_PREFILTER_PATTERNS = _iter_patterns(RE_PREFILTER)

def looks_relevant(s: str) -> bool:
    return isinstance(s, str) and bool(RE_PREFILTER.search(s))

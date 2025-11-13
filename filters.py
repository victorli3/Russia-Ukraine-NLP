# filters.py
# ---------------------------------------------------------------------------
# Regex prefilters for "Made in USA" rhetoric, split by category.
# - RE_PREFILTER: broad recall for any likely sentence (used by filter_utils)
# - RE_BY_CATEGORY: precise, per-category lookahead patterns you can use
# ---------------------------------------------------------------------------

import re

# ─────────────────────────────────────────────────────────────────────────────
# Core cue: "Made in USA" (and close synonyms)
# Keep this generous—prefilter wants recall.
# ─────────────────────────────────────────────────────────────────────────────
MUSA_CUE = r"""
(?:\bmade\s+in\s+(?:the\s+)?(?:usa|u\.s\.a\.|america)\b
 | \bamerican[-\s]?made\b
 | \bu\.s\.-?made\b
 | \bus-?made\b
 | \bbuy\s+american\b
 | \bsupport(?:ing)?\s+(?:american|u\.s\.)\s+(?:manufacturing|production)\b
 | \bdomestic\s+(?:u\.s\.|american)?\s*(?:production|manufacturing)\b
)
"""

# ─────────────────────────────────────────────────────────────────────────────
# Effect / rationale cues per category
# (Used with lookaheads that ALSO require MUSA_CUE in the same sentence.)
# ─────────────────────────────────────────────────────────────────────────────
JOB_CUE = r"""
(?:jobs?|employment|workers?|workforce|union(?:\s+jobs?)?|paychecks?|livelihoods|
  good[-\s]?paying|middle[-\s]?class\s+jobs?|keep(?:ing)?\s+jobs?|bring(?:ing)?\s+back\s+jobs?)
"""

MANUF_CUE = r"""
(?:manufactur(?:e|ing)|industrial\s+base|domestic\s+(?:capacity|production)|
  factor(?:y|ies)|plant|plants|supply\s+chains?|onshor\w*|reshor\w*|
  rebuild\w*|reviv\w*|strengthen\w*|expand\w*)
"""

MAGA_CUE = r"""
(?:MAGA|Make\s+America\s+Great\s+Again|America[-\s]?First)
"""

ANTI_GLOB_CUE = r"""
(?:reject(?:ing)?\s+(?:globali[sz]ation|foreign\s+(?:imports|goods|products)|cheap\s+foreign\s+(?:goods|products))
 |avoid(?:ing)?\s+(?:foreign\s+(?:imports|goods|products)|chinese\s+imports?)
 |stop(?:ping)?\s+(?:rely(?:ing|ance)|depend(?:ing|ence)?)\s+on\s+(?:foreign|overseas|chinese)\s+(?:imports?|goods|products)
 |done\s+relying\s+on\s+(?:chinese|foreign)\s+(?:imports?|goods|products)
 |decoupl\w+\s+from\s+china
 |reduce\w*\s+dependen\w+\s+on\s+china
 |say\s+no\s+to\s+cheap\s+foreign\s+(?:goods|products)
)
"""

# ─────────────────────────────────────────────────────────────────────────────
# Per-category patterns: sentence must contain BOTH a Made-in-USA cue and the
# category cue. Lookaheads keep this order-agnostic within the sentence.
# ─────────────────────────────────────────────────────────────────────────────
CATEGORY_PATTERNS = {
    "job_creation":                       rf"(?=.*{MUSA_CUE})(?=.*{JOB_CUE}).*",
    "manufacturing_strength":             rf"(?=.*{MUSA_CUE})(?=.*{MANUF_CUE}).*",
    "maga_america_first":                 rf"(?=.*{MUSA_CUE})(?=.*{MAGA_CUE}).*",
    "anti_globalization_import_rejection":rf"(?=.*{MUSA_CUE})(?=.*{ANTI_GLOB_CUE}).*",
}

# Compiled per-category regexes (case-insensitive, dot matches newline, verbose)
RE_PREFILTER = re.compile(
    rf"""(?ix)  # i: case-insensitive, x: verbose
    (?: {MUSA_CUE}
      | {MAGA_CUE}
      | {ANTI_GLOB_CUE}
      | {JOB_CUE}
      | {MANUF_CUE}
    )
    """,
    # re.IGNORECASE | re.VERBOSE are already implied by (?ix) above
)

# ─────────────────────────────────────────────────────────────────────────────
# Broad prefilter used by filter_utils.looks_relevant(...)
# We include:
#   • Any explicit Made-in-USA cue (primary gate)
#   • MAGA/America First or explicit “Chinese imports/cheap foreign goods”
#     even if a sentence forgets to repeat "Made in U

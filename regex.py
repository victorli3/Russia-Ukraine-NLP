# scripts/regex_only_filter.py
import re
import pandas as pd
from config import DATA_CSV, OUTPUT_CSV
from filters import PREFILTER_PATTERNS

OUTPUT_COLUMNS = ["text", "asin", "brand_name", "parent_asin", "user_id", "date", "title"]

def main():
    # Compile a single case-insensitive pattern from your list
    pattern = re.compile("|".join(PREFILTER_PATTERNS), re.IGNORECASE)

    # Read input
    df = pd.read_csv(
        DATA_CSV,
        encoding="utf-8",
        encoding_errors="replace",
        low_memory=False,
        on_bad_lines="skip",
    )

    # Ensure required columns exist (create empty ones if missing)
    for col in OUTPUT_COLUMNS:
        if col not in df.columns:
            df[col] = ""

    # Text as string, NA-safe
    text_series = df["text"].astype(str)

    # Keep only non-empty text that hits the pattern
    mask_nonempty = text_series.str.strip().ne("")
    mask_hit = text_series.str.contains(pattern, na=False)
    out = df.loc[mask_nonempty & mask_hit, OUTPUT_COLUMNS]

    out.to_csv(OUTPUT_CSV, index=False)

if __name__ == "__main__":
    main()

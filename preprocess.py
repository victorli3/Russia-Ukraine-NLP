# scripts/preprocess.py
import csv
import pandas as pd
from tqdm import tqdm
from pathlib import Path
from config import DATA_CSV, OUTPUT_CSV
import logging

def load_dataframe() -> pd.DataFrame:
    """
    Load and preprocess the articles CSV.

    Steps:
    1) Read with utf-8, replacing any invalid bytes, and low_memory=False to avoid dtype inference issues.
    2) Skip malformed lines automatically.
    3) Keep only the four core columns: article_id, entry_id, company_name, content.
    4) Drop rows where `content` is null, empty, or consists only of whitespace.
    5) Drop rows where `content` is implausibly short (<= 30 chars).

    Returns:
        A pandas DataFrame with clean, relevant articles ready for sentence-splitting.
    """
    # 1) Read entire CSV with error-tolerant encoding
    df = pd.read_csv(
        DATA_CSV,
        encoding="utf-8",
        encoding_errors="replace",
        low_memory=False,
        on_bad_lines="skip",            # pandas ≥1.4
    )

    # 2) Ensure only the first four columns (in case source has extras)
    #    and rename/reorder to the expected schema.
    expected = ["asin", "brand_name", "parent_asin", "user_id", "date", "title", "text"]
    # If columns are in a different order or have extras, select by name:
    df = df.loc[:, expected]

    # 3) Drop any rows with missing or blank content
    mask = (
        df["text"].notna() &                          # not null
        df["text"].str.strip().astype(bool) &         # not empty/whitespace
        (df["text"].str.len() > 30)                   # longer than 30 chars
    )
    df = df.loc[mask]

    return df

def setup_output():
    # Only these three columns will be written
    cols = ["text","category","title","asin", "brand_name", "parent_asin", "user_id", "date"]

    # If OUTPUT_CSV doesn’t exist yet, open in write mode and write header;
    # otherwise append (and ignore any extra keys in your row dicts)
    mode = "w" 
    out_f = open(OUTPUT_CSV, mode, newline="", encoding="utf-8")

    writer = csv.DictWriter(
        out_f,
        fieldnames=cols,
        extrasaction="ignore"   # drop any keys not in fieldnames
    )
    if mode == "w":
        writer.writeheader()
    return out_f, writer

def iterate_articles(df):
    # yield (row_number, row) with a tqdm bar
    for i, row in enumerate(df.to_dict(orient="records"), 1):
        yield i, row

def split_sentences(nlp, text):
    # returns list of cleaned sentence-strings
    return [
        sent.text.strip().replace('""','"').replace('"', r'\"')
        for sent in nlp(text or "").sents
    ]

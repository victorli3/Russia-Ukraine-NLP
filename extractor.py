# scripts/extractor.py

from typing import List, Optional, Dict, Any, Generator
from filter_utils import looks_relevant
from gpt_client import batch_gpt_call


def extract_quotes_batch(
    sentences: List[str]
) -> List[Optional[Dict[str, str]]]:
    """
    Identify relevant sentences and extract quotes using a batched GPT call.

    Args:
        sentences: List of sentence strings from an article.
      
    Returns:
        A list matching the length of `sentences`, where each element is either:
        - A 'quote' for extracted sentences.
        - None for sentences without a relevant quote.
    """
    # 1) Pre-filter sentences
    relevant_indices: List[int] = []
    relevant_sentences: List[str] = []
    for idx, sentence in enumerate(sentences):
        if looks_relevant(sentence):
            relevant_indices.append(idx)
            relevant_sentences.append(sentence)



    # 2) If nothing passed the filter, return all None
    if not relevant_sentences:
        return [None] * len(sentences)

        # after building relevant_sentences/relevant_indices, before batch_gpt_call(...)
    passed = len(relevant_sentences)
    total = len(sentences)
    if passed:
        print(f"[prefilter] kept {passed}/{total} ({passed/total:.1%}); calling GPT", flush=True)
    else:
        print(f"[prefilter] kept 0/{total}; skipping GPT", flush=True)


    # 3) Fire off one GPT batch call
    raw_responses = batch_gpt_call(relevant_sentences) or []
    valid_responses = [
        resp for resp in raw_responses
        if resp 
        and resp.get("category", "").strip().lower() != "null" 
        and resp.get("quote")
    ]

    # 4) Scatter results back into original positions
    output: List[Optional[Dict[str, str]]] = [None] * len(sentences)
    for resp in valid_responses:
        # GPT indices are 1-based relative to the batch
        batch_idx = resp.get("index", 0) - 1
        if 0 <= batch_idx < len(relevant_indices):
            orig_idx = relevant_indices[batch_idx]
            output[orig_idx] = {
                "category": resp["category"],
                "quote":    resp["quote"]
            }
    

    return output


# scripts/extractor.py (near top)
ALLOWED = {
    "job_creation",
    "manufacturing_strength",
    "maga_america_first",
    "anti_globalization_import_rejection",
}

# scripts/extractor.py or scripts/main.py (wherever process_article lives)
def process_article(row, nlp):
    """
    row: dict with keys: text, title, asin, brand_name, parent_asin, user_id, date
    returns: list[dict] ready for csv.DictWriter
    """
    text = (row.get("text") or "").strip()
    if not text:
        return []

    # your sentence splitting
    sentences = [s.text.strip() for s in nlp(text).sents if s.text.strip()]

    results = extract_quotes_batch(sentences)
    records = []

    for res in results:
        if not res:
            continue
        cat = (res.get("category") or "").strip().lower()
        quote = (res.get("quote") or "").strip()
        if not quote or cat not in ALLOWED:
            continue  # never invent or “fallback” a category

        records.append({
            "text": quote,
            "category": cat,
            "title": row.get("title", ""),
            "asin": row.get("asin", ""),
            "brand_name": row.get("brand_name", ""),
            "parent_asin": row.get("parent_asin", ""),
            "user_id": row.get("user_id", ""),
            "date": row.get("date", ""),
        })

    print(f"[article] emitting {len(records)} rows from {len(sentences)} sentences")
    if records:
        print(f"[article] sample -> {records[0]['category']}: {records[0]['text'][:80]!r}")
    return records

from pathlib import Path
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

from config import OUTPUT_CSV, BAD_LOG
from preprocess import load_dataframe, setup_output, iterate_articles
from extractor import process_article
import spacy
from langdetect import detect, LangDetectException
from deep_translator import GoogleTranslator
from functools import lru_cache



def worker(row, nlp):
    """
    Process a single article: extract quotes and return list of records.
    """

    # one shared client + cache
    translator = GoogleTranslator(source="auto", target="en")

    @lru_cache(maxsize=10_000)
    def translate_text(q: str) -> str:
        return translator.translate(q)
    

    records = []
    try:
        for rec in process_article(row, nlp):
            records.append(rec)
    except Exception as e:
        logging.error("Article failed: %s", e)
    return records


def main():
    # ─── Clear old false-negatives & missed-prefilter logs ─────────────
    open("reports/false_negatives.csv", "w", encoding="utf-8").close()
    open("reports/missed_prefilter_sentences.txt", "w", encoding="utf-8").close()

    # ─── Reset output files ────────────────────────────────────────
    open(OUTPUT_CSV, "w", encoding="utf-8").close()
    open(BAD_LOG,    "w", encoding="utf-8").close()

    # Initialize spaCy sentencizer
    nlp = spacy.blank("xx")
    nlp.add_pipe("sentencizer")

    # Load data and prepare CSV writer
    df = load_dataframe()
    out_f, writer = setup_output()

    # Collect articles and total count
    articles = list(iterate_articles(df))  # yields (index, row)
    total = len(articles)


    # Process in parallel with a progress bar
    progress = tqdm(total=total, desc="Articles processed")
    with ThreadPoolExecutor(max_workers=20) as pool:
        futures = {
            pool.submit(worker, row, nlp): row
            for _, row in articles
        }
        for fut in as_completed(futures):
            for rec in fut.result():
                writer.writerow(rec)
            progress.update(1)
    progress.close()

    out_f.close()
    print(f"Done! Quotes written to {Path(OUTPUT_CSV).resolve()}")


if __name__ == "__main__":
    import cProfile, pstats

    profiler = cProfile.Profile()
    profiler.enable()

    main()

    profiler.disable()
    stats = pstats.Stats(profiler).sort_stats("cumtime")
    stats.print_stats(20)

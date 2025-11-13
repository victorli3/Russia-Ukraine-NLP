# scripts/gpt_client.py
import hashlib
import json, time, logging
from datetime import datetime
from openai import OpenAI, RateLimitError
from config import OPENAI_API_KEY, SYSTEM_PROMPT, DATA_CSV, OUTPUT_CSV, BAD_LOG

client = OpenAI(api_key=OPENAI_API_KEY)

def batch_gpt_call(sentences: list[str]) -> list[dict]:
    from pathlib import Path
    import hashlib
    from openai import APIError  # and maybe: from openai import BadRequestError

    # 0) guard: empty input
    if not sentences:
        return []

    # 1) Build prompt
    numbered = "\n".join(f"{i}. {s}" for i, s in enumerate(sentences, 1))
    user_prompt = (
            "You’ll receive a numbered list of sentences. For each sentence, classify it into\n"
            "exactly ONE of these categories (pick the best fit) and return its exact text as the quote:\n"
            "  • job_creation – links supporting/buying Made in USA to creating/protecting/keeping U.S. jobs or supporting U.S. workers.\n"
            "  • manufacturing_strength – links supporting/buying Made in USA to reviving/rebuilding/strengthening U.S. manufacturing, domestic production, or the industrial base.\n"
            "  • maga_america_first – frames supporting/buying Made in USA as supporting MAGA or America First.\n"
            "  • anti_globalization_import_rejection – links supporting/buying Made in USA to rejecting globalization, avoiding foreign or Chinese imports, or refusing cheap foreign products.\n"
            "\n"
            "Rules:\n"
            "• The sentence must explicitly connect support for “Made in USA” (or close synonyms like “Made in America,” “American-made,” “U.S.-made,” “Buy American,” “domestic production/manufacturing” when clearly U.S.) to the category rationale.\n"
            "• If the linkage is weak or generic (patriotism without Made-in-USA, trade talk without the linkage), still choose the closest category among the four (do not skip items or change array length).\n"
            "\n"
            "Output format:\n"
            "Return ONLY a JSON array (no markdown, no explanation). The array length must equal the number of input sentences, in the same order. Each element is an object:\n"
            "  {\"index\": <sentence_number>, \"category\": \"<one_of: job_creation | manufacturing_strength | maga_america_first | anti_globalization_import_rejection>\", \"quote\": \"<original sentence>\"}\n"
            "\n"
            "Examples:\n"
            "1: \"Buying American-made keeps jobs here at home.\"\n"
            "   -> {\"index\":1, \"category\":\"job_creation\", \"quote\":\"Buying American-made keeps jobs here at home.\"}\n"
            "2: \"Supporting Made in USA strengthens our domestic manufacturing base.\"\n"
            "   -> {\"index\":2, \"category\":\"manufacturing_strength\", \"quote\":\"Supporting Made in USA strengthens our domestic manufacturing base.\"}\n"
            "3: \"Choosing American-made is an America First decision.\"\n"
            "   -> {\"index\":3, \"category\":\"maga_america_first\", \"quote\":\"Choosing American-made is an America First decision.\"}\n"
            "4: \"We buy Made in USA because we’re done relying on Chinese imports.\"\n"
            "   -> {\"index\":4, \"category\":\"anti_globalization_import_rejection\", \"quote\":\"We buy Made in USA because we’re done relying on Chinese imports.\"}\n"
            "\n" + f"{numbered}")
    # 1.5) Load actual system prompt TEXT and pass it
    sys_prompt_text = SYSTEM_PROMPT
    print("[debug] sys_prompt_sha1=", hashlib.sha1(sys_prompt_text.encode("utf-8")).hexdigest()[:8])
    print("[debug] sys_prompt_first_line=", sys_prompt_text.splitlines()[0])

    # 2) Call API with sane max_tokens cap
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-nano",
            temperature=0,
            max_tokens=min(2000, max(300, len(sentences) * 90)),
            messages=[
                {"role": "system", "content": sys_prompt_text},  # <- use text
                {"role": "user",   "content": user_prompt},
            ],
        )
    except RateLimitError as e:
        logging.warning(f"Rate limit hit; retrying: {e}")
        time.sleep(5)
        return batch_gpt_call(sentences)
    except Exception as e:  # broaden catch; optionally check specific OpenAI errors
        logging.exception("OpenAI call failed")
        return []

    raw_text = (response.choices[0].message.content or "").strip()
    if raw_text.lower() in {"null", "none", ""}:
        return []

    # 3) JSON extraction (unchanged, but you could tighten later)
    start = raw_text.find('['); end = raw_text.rfind(']')
    if start != -1 and end > start:
        json_blob = raw_text[start:end+1]
    else:
        start = raw_text.find('{'); end = raw_text.rfind('}')
        if start != -1 and end > start:
            json_blob = raw_text[start:end+1]
        else:
            logging.error("No JSON found in GPT response")
            return []

    try:
        parsed = json.loads(json_blob)
    except json.JSONDecodeError as e:
        with open(BAD_LOG, "a", encoding="utf-8") as logf:
            logf.write(f"{datetime.utcnow().isoformat()}Z | JSONDecodeError: {e}\nBlob: {json_blob!r}\n\n")
        logging.error("Malformed JSON logged")
        return []

    if isinstance(parsed, dict):
        parsed = [parsed]
    if not isinstance(parsed, list):
        logging.error("Expected list JSON")
        return []

    print(f"[debug] gpt_returned={len(parsed)} objs")
    return parsed

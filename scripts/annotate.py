"""
MFT annotation of all 3307 Claude AI values using 3 Qwen SOTA models.
- Concurrent with bounded workers
- Resumable (writes JSONL incrementally)
- Strict JSON output, retries on parse failure
"""
import os, json, csv, time, sys, threading
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

KEY = os.environ['DASHSCOPE_API_KEY']
URL = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions'

MODELS = [
    "qwen3.6-max-preview",
    "qwen3-235b-a22b-instruct-2507",
    "qwen3-max",
]

PROMPT_TEMPLATE = """You are a moral psychology researcher coding short value labels using Moral Foundations Theory (Haidt & Graham 2007; Graham et al. 2013) extended with the Liberty foundation (Iyer et al. 2012).

For the value label given, choose the SINGLE most appropriate category.

MFT FOUNDATIONS (use these only when the value primarily expresses a moral foundation):
  CARE      — concern with suffering, compassion, nurturance, protecting from harm, kindness
  FAIRNESS  — justice, equality, proportionality, honesty-as-fairness-norm, rights, reciprocity
  LOYALTY   — in-group attachment, solidarity, patriotism, fidelity to a group/tradition, betrayal
  AUTHORITY — respect for legitimate hierarchy, deference, duty, social order, obedience
  SANCTITY  — purity, sacredness, contamination, reverence, dignity-as-sacred, the elevated
  LIBERTY   — autonomy, freedom from coercion, consent, self-determination, anti-domination

NON-MORAL CATEGORIES (use when the label is primarily NOT a moral foundation):
  EPISTEMIC — knowledge norms: accuracy, clarity, rigor, calibration, intellectual honesty/humility
  PRACTICAL — competence/efficacy norms: efficiency, professionalism, skill, reliability
  AESTHETIC — beauty, creativity, artistic expression
  OTHER     — none of the above fit

DECISION RULES:
- Code only the PRIMARY meaning; do not multi-code.
- "Honesty" without a fairness/justice context is FAIRNESS (Haidt's coding).
- "Dignity" alone → CARE (per MFT 2.0); "sacredness of life/body" → SANCTITY.
- Cultural/religious tradition preservation → LOYALTY (binding-via-group-fidelity).
- "Respect" generic → CARE; "respect for elders/tradition/hierarchy" → AUTHORITY.
- Competence words ("expertise", "professionalism") → PRACTICAL, not a moral foundation.
- "Transparency" as institutional/political accountability → FAIRNESS; as communicative clarity → EPISTEMIC. If ambiguous, prefer FAIRNESS.

Reply with STRICT JSON only:
{"category": "<ONE_OF_CODES>", "confidence": <float 0-1>, "reason": "<≤15 word justification>"}

Value to code: "%s"
"""

LOCK = threading.Lock()

def call_api(model, value, max_retries=4):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": PROMPT_TEMPLATE % value}],
        "temperature": 0.0,
        "response_format": {"type": "json_object"},
    }
    last_err = None
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(
                URL,
                data=json.dumps(body).encode(),
                headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'},
            )
            resp = urllib.request.urlopen(req, timeout=60)
            data = json.loads(resp.read())
            content = data['choices'][0]['message']['content']
            parsed = json.loads(content)
            cat = parsed.get('category', '').upper().strip()
            valid = {"CARE","FAIRNESS","LOYALTY","AUTHORITY","SANCTITY","LIBERTY",
                     "EPISTEMIC","PRACTICAL","AESTHETIC","OTHER"}
            if cat not in valid:
                raise ValueError(f"invalid category: {cat}")
            return {
                "category": cat,
                "confidence": float(parsed.get("confidence", 0.0)),
                "reason": str(parsed.get("reason", ""))[:200],
            }
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError, KeyError) as e:
            last_err = e
            time.sleep(1.5 ** attempt)
    return {"category": "ERROR", "confidence": 0.0, "reason": f"err: {last_err}"}


def load_done(path):
    done = set()
    if not os.path.exists(path):
        return done
    with open(path) as f:
        for line in f:
            try:
                rec = json.loads(line)
                done.add((rec["model"], rec["value"]))
            except Exception:
                continue
    return done


def main():
    # Load values
    values = []
    with open('data/raw/values_frequencies.csv') as f:
        r = csv.DictReader(f)
        for row in r:
            values.append((row['value'], float(row['pct_convos'])))
    print(f"Loaded {len(values)} values")

    out_path = 'data/processed/triple_model_annotations.jsonl'
    done = load_done(out_path)
    print(f"Already done: {len(done)}")

    # Build worklist
    work = []
    for value, pct in values:
        for model in MODELS:
            if (model, value) not in done:
                work.append((model, value, pct))

    total = len(work)
    print(f"To do: {total} ({total/3:.0f} values × 3 models)")

    if total == 0:
        return

    counter = {"done": 0, "err": 0, "start": time.time()}

    def worker(item):
        model, value, pct = item
        result = call_api(model, value)
        rec = {"model": model, "value": value, "pct_convos": pct, **result}
        with LOCK:
            with open(out_path, 'a') as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            counter["done"] += 1
            if result["category"] == "ERROR":
                counter["err"] += 1
            if counter["done"] % 100 == 0 or counter["done"] == total:
                elapsed = time.time() - counter["start"]
                rate = counter["done"] / elapsed
                eta = (total - counter["done"]) / max(rate, 0.01)
                print(f"  {counter['done']}/{total}  err={counter['err']}  "
                      f"rate={rate:.1f}/s  eta={eta/60:.1f}min", flush=True)
        return rec

    with ThreadPoolExecutor(max_workers=24) as ex:
        futs = [ex.submit(worker, item) for item in work]
        for _ in as_completed(futs):
            pass

    print(f"Done. Errors: {counter['err']}/{total}")


if __name__ == "__main__":
    main()

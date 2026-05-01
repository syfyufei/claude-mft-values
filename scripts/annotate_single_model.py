"""Fast single-model run: qwen3-max only, all 3307 values."""
import os, json, csv, time, threading
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys
sys.path.insert(0, 'scripts')
from annotate import call_api, load_done

OUT = 'data/processed/qwen3max_single_model_annotations.jsonl'
MODEL = "qwen3-max"

values = []
with open('data/raw/values_frequencies.csv') as f:
    for row in csv.DictReader(f):
        values.append((row['value'], float(row['pct_convos'])))

done = load_done(OUT)
print(f"Loaded {len(values)} values, already done: {len(done)}")

work = [(v, p) for v, p in values if (MODEL, v) not in done]
print(f"To do: {len(work)}")

LOCK = threading.Lock()
counter = {"done": 0, "err": 0, "start": time.time()}
total = len(work)

def worker(item):
    value, pct = item
    r = call_api(MODEL, value)
    rec = {"model": MODEL, "value": value, "pct_convos": pct, **r}
    with LOCK:
        with open(OUT, 'a') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        counter["done"] += 1
        if r["category"] == "ERROR":
            counter["err"] += 1
        if counter["done"] % 200 == 0 or counter["done"] == total:
            elapsed = time.time() - counter["start"]
            rate = counter["done"]/elapsed
            eta = (total - counter["done"])/max(rate, 0.01)
            print(f"  {counter['done']}/{total}  err={counter['err']}  rate={rate:.1f}/s  eta={eta/60:.1f}min", flush=True)

with ThreadPoolExecutor(max_workers=32) as ex:
    list(as_completed([ex.submit(worker, w) for w in work]))

print(f"Done. errors: {counter['err']}/{total}")

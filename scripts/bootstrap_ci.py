"""Bootstrap CI on triple-model majority-vote results."""
import json, csv, random
from collections import Counter, defaultdict

CATS = ["CARE","FAIRNESS","LOYALTY","AUTHORITY","SANCTITY","LIBERTY",
        "EPISTEMIC","PRACTICAL","AESTHETIC","OTHER"]
MFT = ["CARE","FAIRNESS","LOYALTY","AUTHORITY","SANCTITY","LIBERTY"]
INDIV = ["CARE","FAIRNESS","LIBERTY"]
BIND = ["LOYALTY","AUTHORITY","SANCTITY"]

# Load majority-voted labels
records = []
for line in open('data/processed/triple_model_annotations.jsonl'):
    r = json.loads(line)
    if r['category'] != 'ERROR':
        records.append(r)

# Group by value, compute majority
by_value = defaultdict(list)
for r in records:
    by_value[r['value']].append((r['category'], r['confidence'], r['pct_convos']))

majority = {}
for v, lst in by_value.items():
    if len(lst) < 3: continue
    cats = [c for c, _, _ in lst]
    cnt = Counter(cats)
    top_cat, top_n = cnt.most_common(1)[0]
    pct = lst[0][2]
    confs = [conf for c, conf, _ in lst if c == top_cat]
    majority[v] = (top_cat, pct, top_n, sum(confs)/len(confs))

print(f"Total values with 3-model majority: {len(majority)}")

def compute(vals):
    """vals: list of (cat, pct). Returns (I:B ratio, MFT%, Sanctity%, etc)"""
    d = Counter()
    tw = 0.0
    for cat, pct in vals:
        d[cat] += pct; tw += pct
    mft = sum(d.get(c,0) for c in MFT)
    indiv = sum(d.get(c,0) for c in INDIV)
    bind = sum(d.get(c,0) for c in BIND)
    return {
        "ratio": indiv/bind if bind > 0 else float('inf'),
        "mft_pct": mft/tw*100,
        "sanctity_pct_mft": d.get('SANCTITY',0)/mft*100 if mft else 0,
        "binding_pct_mft": bind/mft*100 if mft else 0,
        "indiv_pct_mft": indiv/mft*100 if mft else 0,
    }

# Point estimate
vals = [(cat, pct) for v, (cat, pct, _, _) in majority.items()]
point = compute(vals)
print(f"\nPOINT ESTIMATES (3-model majority):")
print(f"  I:B ratio       = {point['ratio']:.2f} : 1")
print(f"  MFT % of total  = {point['mft_pct']:.2f}%")
print(f"  Indiv % of MFT  = {point['indiv_pct_mft']:.2f}%")
print(f"  Binding % MFT   = {point['binding_pct_mft']:.2f}%")
print(f"  Sanctity % MFT  = {point['sanctity_pct_mft']:.2f}%")

# Bootstrap (resample values with replacement)
random.seed(42)
n_boot = 5000
boots = {k: [] for k in point}
for _ in range(n_boot):
    sample = random.choices(vals, k=len(vals))
    s = compute(sample)
    for k in s:
        if s[k] != float('inf'):
            boots[k].append(s[k])

def ci(arr, lo=2.5, hi=97.5):
    a = sorted(arr); n = len(a)
    return a[int(n*lo/100)], a[int(n*hi/100)]

print(f"\nBOOTSTRAP 95% CI (n={n_boot}, resampling values):")
for k in ["ratio", "mft_pct", "indiv_pct_mft", "binding_pct_mft", "sanctity_pct_mft"]:
    a = boots[k]
    if a:
        lo, hi = ci(a)
        med = sorted(a)[len(a)//2]
        print(f"  {k:18s}  median={med:7.2f}  95% CI = [{lo:7.2f}, {hi:7.2f}]")

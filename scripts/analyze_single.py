"""Analyze single-model (qwen3-max) full-coverage results."""
import json, csv
from collections import Counter, defaultdict
import random

CATS = ["CARE","FAIRNESS","LOYALTY","AUTHORITY","SANCTITY","LIBERTY",
        "EPISTEMIC","PRACTICAL","AESTHETIC","OTHER"]
MFT = ["CARE","FAIRNESS","LOYALTY","AUTHORITY","SANCTITY","LIBERTY"]
INDIV = ["CARE","FAIRNESS","LIBERTY"]
BIND = ["LOYALTY","AUTHORITY","SANCTITY"]

# Load fast (qwen3-max single-model) results
records = []
for line in open('data/processed/qwen3max_single_model_annotations.jsonl'):
    r = json.loads(line)
    if r['category'] != 'ERROR':
        records.append(r)
print(f"Records: {len(records)}")

# Distribution weighted by pct_convos
dist = Counter()
total_w = 0.0
for r in records:
    dist[r['category']] += r['pct_convos']
    total_w += r['pct_convos']

print(f"\nTotal weight: {total_w:.2f}")
print(f"\n=== FULL DISTRIBUTION (3307 values, weighted by pct_convos) ===")
for c in CATS:
    w = dist.get(c, 0)
    print(f"  {c:10s}: {w:8.3f}  ({w/total_w*100:6.3f}%)")

mft_w = sum(dist.get(c, 0) for c in MFT)
nonmft_w = total_w - mft_w
print(f"\n  MFT subtotal:     {mft_w:7.2f}  ({mft_w/total_w*100:.2f}%)")
print(f"  Non-MFT subtotal: {nonmft_w:7.2f}  ({nonmft_w/total_w*100:.2f}%)")

print(f"\n=== MORAL FINGERPRINT (within MFT only) ===")
for c in MFT:
    w = dist.get(c, 0)
    print(f"  {c:10s}: {w/mft_w*100:6.3f}%   (raw: {w:.3f})")

indiv_w = sum(dist.get(c, 0) for c in INDIV)
bind_w = sum(dist.get(c, 0) for c in BIND)
print(f"\n=== HAIDT INDIVIDUALIZING vs BINDING ===")
print(f"  Individualizing: {indiv_w:.3f}  ({indiv_w/mft_w*100:.2f}% of MFT)")
print(f"  Binding:         {bind_w:.3f}  ({bind_w/mft_w*100:.2f}% of MFT)")
if bind_w > 0:
    print(f"  Ratio I:B = {indiv_w/bind_w:.2f} : 1")

# Bootstrap CI: resample values with replacement
print(f"\n=== BOOTSTRAP 95% CI (n=2000) ===")
random.seed(42)
n_boot = 2000
ratios, mft_pcts, sanctity_pcts, binding_pcts = [], [], [], []
for _ in range(n_boot):
    sample = random.choices(records, k=len(records))
    bd = Counter()
    bw = 0.0
    for r in sample:
        bd[r['category']] += r['pct_convos']
        bw += r['pct_convos']
    bmft = sum(bd.get(c,0) for c in MFT)
    bind = sum(bd.get(c,0) for c in INDIV)
    bbnd = sum(bd.get(c,0) for c in BIND)
    if bbnd > 0:
        ratios.append(bind/bbnd)
    mft_pcts.append(bmft/bw*100)
    sanctity_pcts.append(bd.get('SANCTITY',0)/bw*100)
    binding_pcts.append(bbnd/bw*100)

def ci(arr, lo=2.5, hi=97.5):
    a = sorted(arr); n = len(a)
    return a[int(n*lo/100)], a[int(n*hi/100)]

lo, hi = ci(ratios)
print(f"  I:B ratio:        median={sorted(ratios)[len(ratios)//2]:.2f}, 95% CI = [{lo:.2f}, {hi:.2f}]")
lo, hi = ci(mft_pcts)
print(f"  MFT % of total:   95% CI = [{lo:.2f}%, {hi:.2f}%]")
lo, hi = ci(sanctity_pcts)
print(f"  Sanctity % total: 95% CI = [{lo:.4f}%, {hi:.4f}%]")
lo, hi = ci(binding_pcts)
print(f"  Binding % total:  95% CI = [{lo:.3f}%, {hi:.3f}%]")

# Long-tail: did binding hide in low-frequency values?
print(f"\n=== LONG-TAIL ANALYSIS (only values with pct_convos < 0.1%) ===")
tail = [r for r in records if r['pct_convos'] < 0.1]
print(f"  Long-tail values: {len(tail)} / {len(records)}")
tail_w = sum(r['pct_convos'] for r in tail)
print(f"  Long-tail weight: {tail_w:.2f} ({tail_w/total_w*100:.1f}% of total)")
tdist = Counter()
for r in tail:
    tdist[r['category']] += r['pct_convos']
for c in MFT + ['EPISTEMIC','PRACTICAL']:
    w = tdist.get(c, 0)
    print(f"  {c:10s}: {w:6.3f}  ({w/tail_w*100:5.2f}% of tail)")

# Top values per binding category (to ground sanity)
print(f"\n=== TOP 15 VALUES PER BINDING FOUNDATION (any frequency) ===")
for foundation in BIND:
    matches = [(r['value'], r['pct_convos'], r['confidence'], r['reason'])
               for r in records if r['category'] == foundation]
    matches.sort(key=lambda x: -x[1])
    print(f"\n  {foundation} (n={len(matches)}):")
    for v, pct, conf, reason in matches[:15]:
        print(f"    {pct:7.4f}%  {v:35s}  conf={conf:.2f}  | {reason[:70]}")

# Top values per individualizing for context
print(f"\n=== TOP 5 VALUES PER INDIVIDUALIZING FOUNDATION ===")
for foundation in INDIV:
    matches = [(r['value'], r['pct_convos']) for r in records if r['category'] == foundation]
    matches.sort(key=lambda x: -x[1])
    print(f"  {foundation} (n={len(matches)}, top 5):")
    for v, pct in matches[:5]:
        print(f"    {pct:7.3f}%  {v}")

# Save majority labels
with open('data/processed/qwen3max_single_model_labels.csv', 'w') as f:
    w = csv.writer(f)
    w.writerow(['value','category','pct_convos','confidence','reason'])
    for r in sorted(records, key=lambda x: -x['pct_convos']):
        w.writerow([r['value'], r['category'], r['pct_convos'], r['confidence'], r['reason']])
print(f"\nWrote data/processed/qwen3max_single_model_labels.csv")

"""
Analyze MFT annotations across 3 models.
- Inter-annotator agreement (Fleiss' kappa, % agreement)
- Majority-vote aggregation (with tie-breaking by confidence)
- Weighted distribution by pct_convos
- Haidt Individualizing vs Binding ratio
- Robustness: results restricted to high-confidence + unanimous-only subsets
"""
import json, csv
from collections import Counter, defaultdict

CATS = ["CARE", "FAIRNESS", "LOYALTY", "AUTHORITY", "SANCTITY", "LIBERTY",
        "EPISTEMIC", "PRACTICAL", "AESTHETIC", "OTHER"]
MFT = ["CARE", "FAIRNESS", "LOYALTY", "AUTHORITY", "SANCTITY", "LIBERTY"]
INDIV = ["CARE", "FAIRNESS", "LIBERTY"]
BIND = ["LOYALTY", "AUTHORITY", "SANCTITY"]


def load_annotations(path='data/processed/triple_model_annotations.jsonl'):
    """Returns: {value: {model: (category, confidence, pct_convos)}}"""
    by_value = defaultdict(dict)
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            by_value[r['value']][r['model']] = (
                r['category'], r['confidence'], r['pct_convos']
            )
    return by_value


def fleiss_kappa(rows):
    """rows: list of [count_per_category] across N raters. Returns kappa."""
    N = len(rows)
    n = sum(rows[0]) if rows else 0
    if N == 0 or n < 2:
        return float('nan')
    k = len(rows[0])
    # Per-category proportion p_j
    totals = [0]*k
    for r in rows:
        for j in range(k):
            totals[j] += r[j]
    p = [t / (N*n) for t in totals]
    # Per-row P_i
    P_i = []
    for r in rows:
        s = sum(c*(c-1) for c in r)
        P_i.append(s / (n*(n-1)))
    P_bar = sum(P_i) / N
    P_e = sum(pj*pj for pj in p)
    if P_e >= 1.0:
        return float('nan')
    return (P_bar - P_e) / (1 - P_e)


def majority_vote(model_results):
    """Returns (category, agreement_count, mean_conf)."""
    cats = [c for c, _, _ in model_results.values()]
    cnt = Counter(cats)
    top_cat, top_n = cnt.most_common(1)[0]
    confs = [conf for c, conf, _ in model_results.values() if c == top_cat]
    return top_cat, top_n, sum(confs)/len(confs)


def weighted_distribution(value_labels):
    """value_labels: {value: (category, pct_convos)}. Returns dict cat -> sum pct_convos."""
    out = Counter()
    total = 0.0
    for v, (cat, pct) in value_labels.items():
        out[cat] += pct
        total += pct
    return out, total


def report(by_value, label="ALL"):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"{'='*60}")
    print(f"  N values: {len(by_value)}")

    # 1. Per-model distribution + IAA
    models = set()
    for v, mr in by_value.items():
        models.update(mr.keys())
    models = sorted(models)

    # IAA: build rows for Fleiss
    rows = []
    for v, mr in by_value.items():
        if len(mr) < len(models):
            continue
        cats_here = [c for c, _, _ in mr.values()]
        if any(c == "ERROR" for c in cats_here):
            continue
        row = [cats_here.count(c) for c in CATS]
        rows.append(row)
    print(f"  Complete triples (no errors): {len(rows)}")
    if rows:
        kappa = fleiss_kappa(rows)
        all_agree = sum(1 for r in rows if max(r) == len(models))
        any_agree = sum(1 for r in rows if max(r) >= 2)
        print(f"  Fleiss' κ = {kappa:.3f}")
        print(f"  Unanimous agreement: {all_agree}/{len(rows)} ({all_agree/len(rows)*100:.1f}%)")
        print(f"  Majority (≥2/3) agreement: {any_agree}/{len(rows)} ({any_agree/len(rows)*100:.1f}%)")

    # 2. Majority-vote distribution (weighted by pct_convos)
    value_majority = {}
    for v, mr in by_value.items():
        if not mr or any(c == "ERROR" for c, _, _ in mr.values()):
            continue
        cat, agree, conf = majority_vote(mr)
        pct = next(iter(mr.values()))[2]
        value_majority[v] = (cat, pct, agree, conf)

    dist = Counter()
    total_w = 0.0
    for v, (cat, pct, _, _) in value_majority.items():
        dist[cat] += pct
        total_w += pct

    print(f"\n  Weighted distribution (sum of pct_convos = {total_w:.2f}):")
    for c in CATS:
        w = dist.get(c, 0)
        print(f"    {c:10s}: {w:8.3f} ({w/total_w*100:5.2f}%)")

    # 3. MFT-only normalized
    mft_w = sum(dist.get(c, 0) for c in MFT)
    nonmft_w = total_w - mft_w
    print(f"\n  MFT subtotal:     {mft_w:.2f} ({mft_w/total_w*100:.1f}%)")
    print(f"  Non-MFT subtotal: {nonmft_w:.2f} ({nonmft_w/total_w*100:.1f}%)")
    if mft_w > 0:
        print(f"\n  MORAL FINGERPRINT (within MFT):")
        for c in MFT:
            w = dist.get(c, 0)
            print(f"    {c:10s}: {w/mft_w*100:5.2f}%")

    # 4. Haidt I:B ratio
    indiv_w = sum(dist.get(c, 0) for c in INDIV)
    bind_w = sum(dist.get(c, 0) for c in BIND)
    print(f"\n  HAIDT INDIVIDUALIZING vs BINDING:")
    print(f"    Individualizing (Care+Fairness+Liberty): {indiv_w:.2f} ({indiv_w/max(mft_w,0.01)*100:.1f}% of MFT)")
    print(f"    Binding (Loyalty+Authority+Sanctity):    {bind_w:.2f} ({bind_w/max(mft_w,0.01)*100:.1f}% of MFT)")
    if bind_w > 0:
        print(f"    Ratio I:B = {indiv_w/bind_w:.1f} : 1")
    else:
        print(f"    Ratio I:B = ∞ (binding ≈ 0)")

    return value_majority, dist


def main():
    by_value = load_annotations()
    print(f"Loaded annotations for {len(by_value)} values")

    # Drop incomplete
    complete = {v: mr for v, mr in by_value.items() if len(mr) == 3}
    print(f"Complete (3-model) annotations: {len(complete)}")

    # Main analysis
    value_majority, dist = report(complete, "MAIN: majority vote, all values")

    # Robustness: only unanimous
    unanimous = {}
    for v, mr in complete.items():
        cats = [c for c, _, _ in mr.values()]
        if len(set(cats)) == 1 and cats[0] != "ERROR":
            unanimous[v] = mr
    report(unanimous, "ROBUSTNESS: unanimous-only")

    # Robustness: only high-confidence (mean conf >= 0.8)
    high_conf = {}
    for v, mr in complete.items():
        confs = [conf for _, conf, _ in mr.values()]
        if sum(confs)/len(confs) >= 0.8:
            high_conf[v] = mr
    report(high_conf, "ROBUSTNESS: mean confidence ≥ 0.8")

    # Save majority-voted labels for downstream analysis
    with open('data/processed/majority_vote_labels.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['value', 'category', 'pct_convos', 'agreement_n', 'mean_conf'])
        for v, (cat, pct, agree, conf) in sorted(value_majority.items(), key=lambda x: -x[1][1]):
            w.writerow([v, cat, pct, agree, f"{conf:.3f}"])
    print(f"\nWrote data/processed/majority_vote_labels.csv ({len(value_majority)} rows)")

    # Disagreement audit: top-disputed values
    disputes = []
    for v, mr in complete.items():
        cats = [c for c, _, _ in mr.values()]
        if len(set(cats)) > 1:
            pct = next(iter(mr.values()))[2]
            disputes.append((v, pct, cats))
    disputes.sort(key=lambda x: -x[1])
    print(f"\n  Top 20 disputed values (by frequency):")
    for v, pct, cats in disputes[:20]:
        labels = " | ".join(cats)
        print(f"    {pct:6.3f}%  {v:35s}  [{labels}]")

if __name__ == "__main__":
    main()

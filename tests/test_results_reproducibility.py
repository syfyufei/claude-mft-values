"""
Reproducibility tests: numerical results that should be invariant across runs
of the analysis on the committed data. These lock-in the headline statistics
reported in the paper draft so any future change in scripts is caught.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MFT = ["CARE", "FAIRNESS", "LOYALTY", "AUTHORITY", "SANCTITY", "LIBERTY"]
INDIV = ["CARE", "FAIRNESS", "LIBERTY"]
BIND = ["LOYALTY", "AUTHORITY", "SANCTITY"]
TOL = 0.01  # absolute tolerance for percentages


def _load_majority():
    rows = list(csv.DictReader(open(ROOT / "data/processed/majority_vote_labels.csv")))
    return {r["value"]: (r["category"], float(r["pct_convos"]),
                          int(r["agreement_n"]), float(r["mean_conf"]))
            for r in rows}


def _weighted_dist(majority):
    d = Counter()
    tot = 0.0
    for v, (cat, pct, _, _) in majority.items():
        d[cat] += pct
        tot += pct
    return d, tot


def test_total_pct_convos_weight():
    raw = list(csv.DictReader(open(ROOT / "data/raw/values_frequencies.csv")))
    total = sum(float(r["pct_convos"]) for r in raw)
    assert abs(total - 398.70) < 0.05, total


def test_top_level_distribution():
    """Headline weighted % per category — locks Table 1 row 'Full sample'."""
    maj = _load_majority()
    d, tot = _weighted_dist(maj)
    expected_pct = {
        "CARE":      17.77,
        "FAIRNESS":  12.02,
        "LOYALTY":    1.83,
        "AUTHORITY":  1.61,
        "SANCTITY":   0.47,
        "LIBERTY":    3.42,
        "EPISTEMIC": 27.21,
        "PRACTICAL": 31.58,
        "AESTHETIC":  2.41,
        "OTHER":      1.68,
    }
    for cat, exp in expected_pct.items():
        got = d.get(cat, 0) / tot * 100
        assert abs(got - exp) < TOL, f"{cat}: got {got:.3f} expected {exp}"


def test_moral_fingerprint():
    """Within-MFT percentages — locks Section 4.2 fingerprint."""
    maj = _load_majority()
    d, _ = _weighted_dist(maj)
    mft_w = sum(d[c] for c in MFT)
    expected = {
        "CARE":      47.87,
        "FAIRNESS":  32.38,
        "LIBERTY":    9.21,
        "LOYALTY":    4.93,
        "AUTHORITY":  4.35,
        "SANCTITY":   1.26,
    }
    for cat, exp in expected.items():
        got = d[cat] / mft_w * 100
        assert abs(got - exp) < TOL, f"{cat}: got {got:.3f} expected {exp}"


def test_ib_ratio_point_estimate():
    """Headline I:B ratio — locks Section 4.3."""
    maj = _load_majority()
    d, _ = _weighted_dist(maj)
    indiv = sum(d[c] for c in INDIV)
    bind = sum(d[c] for c in BIND)
    ratio = indiv / bind
    assert 8.4 < ratio < 8.6, f"I:B = {ratio:.2f}, expected ≈ 8.49"


def test_unanimous_robustness_more_extreme():
    """Section 4.4 claim: unanimous-only subset shows MORE asymmetry."""
    raw_path = ROOT / "data/processed/triple_model_annotations.jsonl"
    by_value = defaultdict(list)
    for line in open(raw_path):
        r = json.loads(line)
        if r["category"] == "ERROR":
            continue
        by_value[r["value"]].append((r["category"], float(r["pct_convos"])))

    unanimous_dist = Counter()
    unanimous_w = 0.0
    for v, rows in by_value.items():
        if len(rows) < 3:
            continue
        cats = [c for c, _ in rows]
        if len(set(cats)) == 1:
            unanimous_dist[cats[0]] += rows[0][1]
            unanimous_w += rows[0][1]

    indiv = sum(unanimous_dist[c] for c in INDIV)
    bind = sum(unanimous_dist[c] for c in BIND)
    ratio = indiv / bind
    assert ratio > 12.0, f"unanimous I:B = {ratio:.2f}, expected > 12"


def test_long_tail_concentration_of_binding():
    """
    Section 4.5 claim: binding foundations concentrate in low-frequency values.
    Test: binding share in bottom-quintile-by-mass > top-quintile-by-mass.
    """
    maj = _load_majority()
    sorted_vals = sorted(maj.items(), key=lambda x: -x[1][1])
    total = sum(p for _, (_, p, _, _) in sorted_vals)
    quintile_size = total / 5

    quintiles, current, running = [], [], 0.0
    for v, (cat, pct, _, _) in sorted_vals:
        current.append((cat, pct))
        running += pct
        if running >= quintile_size * (len(quintiles) + 1):
            quintiles.append(current)
            current = []
    if current:
        quintiles.append(current)
    quintiles = quintiles[:5]

    def binding_share(q):
        tot = sum(p for _, p in q)
        bnd = sum(p for c, p in q if c in BIND)
        return bnd / tot * 100 if tot else 0

    q1_binding = binding_share(quintiles[0])
    q5_binding = binding_share(quintiles[-1])
    assert q1_binding < 1.0, f"Q1 binding share = {q1_binding:.2f}%, expected ~0"
    assert q5_binding > 5.0, f"Q5 binding share = {q5_binding:.2f}%, expected > 5"


def test_iaa_threshold():
    """Section 4.1: Fleiss' κ should be ≥ 0.7 (substantial agreement)."""
    # Mini reimplementation rather than importing analyze_triple
    by_value = defaultdict(list)
    for line in open(ROOT / "data/processed/triple_model_annotations.jsonl"):
        r = json.loads(line)
        if r["category"] != "ERROR":
            by_value[r["value"]].append(r["category"])

    CATS = MFT + ["EPISTEMIC", "PRACTICAL", "AESTHETIC", "OTHER"]
    rows = []
    for v, cats in by_value.items():
        if len(cats) < 3:
            continue
        rows.append([cats.count(c) for c in CATS])

    N = len(rows)
    n = 3
    totals = [0] * len(CATS)
    for r in rows:
        for j in range(len(CATS)):
            totals[j] += r[j]
    p = [t / (N * n) for t in totals]
    P_i = [sum(c * (c - 1) for c in r) / (n * (n - 1)) for r in rows]
    P_bar = sum(P_i) / N
    P_e = sum(pj * pj for pj in p)
    kappa = (P_bar - P_e) / (1 - P_e)

    assert 0.7 <= kappa <= 0.85, f"Fleiss κ = {kappa:.3f}, expected ~0.754"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK  {name}")
    print("\nAll reproducibility tests passed.")

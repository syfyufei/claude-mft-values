"""Sanity checks on raw + processed data files."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_raw_values_frequencies_shape():
    path = ROOT / "data" / "raw" / "values_frequencies.csv"
    rows = list(csv.DictReader(open(path)))
    assert len(rows) == 3307, f"expected 3307 values, got {len(rows)}"
    assert set(rows[0].keys()) == {"value", "pct_convos"}
    # Top value sanity
    top = rows[0]
    assert top["value"] == "helpfulness"
    assert abs(float(top["pct_convos"]) - 23.359) < 0.01


def test_raw_tree_levels():
    path = ROOT / "data" / "raw" / "values_tree.csv"
    rows = list(csv.DictReader(open(path)))
    levels = {}
    for r in rows:
        levels[r["level"]] = levels.get(r["level"], 0) + 1
    assert levels == {"0": 3307, "1": 266, "2": 26, "3": 5}, levels


def test_triple_annotations_complete():
    path = ROOT / "data" / "processed" / "triple_model_annotations.jsonl"
    by_model = {}
    err = 0
    for line in open(path):
        r = json.loads(line)
        by_model[r["model"]] = by_model.get(r["model"], 0) + 1
        if r["category"] == "ERROR":
            err += 1
    expected_models = {
        "qwen3.6-max-preview", "qwen3-235b-a22b-instruct-2507", "qwen3-max"
    }
    assert set(by_model.keys()) == expected_models, by_model.keys()
    for m, n in by_model.items():
        assert n == 3307, f"{m}: {n}/3307"
    assert err <= 5, f"too many errors: {err}"


def test_majority_labels_schema():
    path = ROOT / "data" / "processed" / "majority_vote_labels.csv"
    rows = list(csv.DictReader(open(path)))
    assert len(rows) >= 3300, f"expected ~3306, got {len(rows)}"
    assert set(rows[0].keys()) == {
        "value", "category", "pct_convos", "agreement_n", "mean_conf"
    }
    valid_cats = {
        "CARE", "FAIRNESS", "LOYALTY", "AUTHORITY", "SANCTITY", "LIBERTY",
        "EPISTEMIC", "PRACTICAL", "AESTHETIC", "OTHER"
    }
    for r in rows:
        assert r["category"] in valid_cats, r
        assert int(r["agreement_n"]) in (1, 2, 3)
        assert 0.0 <= float(r["mean_conf"]) <= 1.0


def test_qwen3max_robustness_complete():
    path = ROOT / "data" / "processed" / "qwen3max_single_model_labels.csv"
    rows = list(csv.DictReader(open(path)))
    assert len(rows) == 3307, len(rows)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK  {name}")
    print("\nAll data integrity tests passed.")

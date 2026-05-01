"""Cross-tabulate MFT labels with Anthropic's 5 top-level categories."""
import csv, json
from collections import Counter, defaultdict

# Build value -> Anthropic top-level category map by walking the tree
parent = {}
name = {}
level = {}
for r in csv.DictReader(open('data/raw/values_tree.csv')):
    cid = r['cluster_id']
    parent[cid] = r['parent_cluster_id']
    name[cid] = r['name']
    level[cid] = int(r['level'])

def get_top(cid):
    while cid in parent and level.get(cid, -1) < 3:
        nxt = parent[cid]
        if not nxt or nxt == cid: break
        cid = nxt
    return name.get(cid, "Unknown")

# Map each level-0 value (raw value name) to top cluster
value_to_top = {}
for r in csv.DictReader(open('data/raw/values_tree.csv')):
    if r['level'] == '0':
        value_to_top[r['name']] = get_top(r['cluster_id'])

# Load majority labels
mft = {}
for r in csv.DictReader(open('data/processed/majority_vote_labels.csv')):
    mft[r['value']] = (r['category'], float(r['pct_convos']))

# Cross-tab
matrix = defaultdict(lambda: Counter())  # anthropic_top -> mft_cat -> weight
totals = Counter()
unmapped = 0
for v, (cat, pct) in mft.items():
    top = value_to_top.get(v)
    if top is None:
        unmapped += 1; continue
    matrix[top][cat] += pct
    totals[top] += pct

print(f"Unmapped values: {unmapped}")
print(f"\n{'='*100}")
print(f"MFT × Anthropic top-level cluster (% within each Anthropic cluster, weighted by pct_convos)")
print(f"{'='*100}\n")

MFT_CATS = ["CARE","FAIRNESS","LIBERTY","LOYALTY","AUTHORITY","SANCTITY"]
NON = ["EPISTEMIC","PRACTICAL","AESTHETIC","OTHER"]
ALL = MFT_CATS + NON

# Print header
print(f"{'Anthropic cat':<20s} {'weight':>8s}", end="")
for c in ALL:
    print(f" {c[:6]:>7s}", end="")
print(" | I:B")
print("-"*120)

for top in ["Practical values","Epistemic values","Social values","Protective values","Personal values"]:
    w = totals[top]
    print(f"{top:<20s} {w:>8.2f}", end="")
    indiv = sum(matrix[top].get(c,0) for c in ["CARE","FAIRNESS","LIBERTY"])
    bind = sum(matrix[top].get(c,0) for c in ["LOYALTY","AUTHORITY","SANCTITY"])
    for c in ALL:
        v = matrix[top].get(c, 0)
        pct = v/w*100 if w else 0
        print(f" {pct:6.1f}%", end="")
    ratio = f"{indiv/bind:.1f}" if bind > 0 else "∞"
    print(f" | {ratio}")

# Save for plotting
with open('data/processed/mft_by_anthropic_cluster.csv', 'w') as f:
    w = csv.writer(f)
    w.writerow(['anthropic_cat', 'mft_cat', 'weight', 'pct_within_anthropic'])
    for top in matrix:
        for c in ALL:
            v = matrix[top].get(c, 0)
            pct = v/totals[top]*100 if totals[top] else 0
            w.writerow([top, c, v, pct])
print("\nSaved data/processed/mft_by_anthropic_cluster.csv")

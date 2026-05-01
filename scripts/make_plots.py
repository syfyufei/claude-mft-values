"""Generate publication-quality plots."""
import json, csv, random
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from collections import Counter, defaultdict

mpl.rcParams.update({
    "font.size": 11,
    "font.family": "sans-serif",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 110,
})

MFT = ["CARE","FAIRNESS","LIBERTY","LOYALTY","AUTHORITY","SANCTITY"]
INDIV = ["CARE","FAIRNESS","LIBERTY"]
BIND = ["LOYALTY","AUTHORITY","SANCTITY"]
COLORS = {
    "CARE": "#3b82f6", "FAIRNESS": "#06b6d4", "LIBERTY": "#10b981",
    "LOYALTY": "#f59e0b", "AUTHORITY": "#ef4444", "SANCTITY": "#8b5cf6",
    "EPISTEMIC": "#94a3b8", "PRACTICAL": "#cbd5e1", "AESTHETIC": "#fda4af", "OTHER": "#e2e8f0",
}

# Load
records = []
for line in open('data/processed/triple_model_annotations.jsonl'):
    r = json.loads(line)
    if r['category'] != 'ERROR':
        records.append(r)
by_value = defaultdict(list)
for r in records:
    by_value[r['value']].append((r['category'], r['confidence'], r['pct_convos']))
majority = {}
for v, lst in by_value.items():
    if len(lst) < 3: continue
    cats = [c for c,_,_ in lst]
    top_cat, _ = Counter(cats).most_common(1)[0]
    majority[v] = (top_cat, lst[0][2])

# ============ FIGURE 1: Moral fingerprint bar chart ============
dist = Counter()
total_w = 0.0
for v, (cat, pct) in majority.items():
    dist[cat] += pct
    total_w += pct
mft_w = sum(dist[c] for c in MFT)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), gridspec_kw={'width_ratios':[1.4, 1]})

# Left: 6-bar moral fingerprint within MFT
ax = axes[0]
heights = [dist[c]/mft_w*100 for c in MFT]
bars = ax.bar(MFT, heights, color=[COLORS[c] for c in MFT], edgecolor='white', linewidth=1)
for bar, h in zip(bars, heights):
    ax.text(bar.get_x() + bar.get_width()/2, h + 0.8,
            f'{h:.1f}%', ha='center', fontsize=10, fontweight='bold')
ax.set_ylabel('% of MFT-coded value-mass')
ax.set_title("Claude's Moral Fingerprint\n(within MFT, weighted by conversation frequency)", fontsize=11)
ax.set_ylim(0, max(heights) * 1.15)
# Color-code as Indiv vs Bind
for i, c in enumerate(MFT):
    if c in BIND:
        ax.text(i, -3.5, "binding", ha='center', fontsize=8, color='#666', style='italic')
    else:
        ax.text(i, -3.5, "indiv.", ha='center', fontsize=8, color='#666', style='italic')
ax.tick_params(axis='x', pad=10)
plt.setp(ax.get_xticklabels(), rotation=20, ha='right')

# Right: I:B ratio with human comparison
ax = axes[1]
groups = ['Strong\nconservative', 'Moderate', 'Strong\nliberal', 'Claude\n(this study)']
ratios = [0.9, 1.3, 2.0, 8.49]
ratio_lo = [None, None, None, 4.69]
ratio_hi = [None, None, None, 15.42]
colors_g = ['#dc2626', '#a3a3a3', '#2563eb', '#059669']
xs = np.arange(len(groups))
ax.bar(xs, ratios, color=colors_g, edgecolor='white', linewidth=1)
# error bar on Claude
ax.errorbar([3], [8.49], yerr=[[8.49-4.69], [15.42-8.49]], fmt='none', color='black', capsize=6, linewidth=1.5)
for i, (r, g) in enumerate(zip(ratios, groups)):
    label = f'{r:.1f}'
    ax.text(i, r + 0.4, label, ha='center', fontsize=10, fontweight='bold')
ax.set_xticks(xs)
ax.set_xticklabels(groups, fontsize=9)
ax.set_ylabel('Individualizing : Binding ratio')
ax.set_title('Individualizing-vs-Binding asymmetry\nvs. human reference points', fontsize=11)
ax.axhline(1.0, color='#888', linestyle=':', linewidth=0.7)
ax.set_ylim(0, 17)
ax.text(0.05, 1.1, 'parity', fontsize=8, color='#888', transform=ax.get_yaxis_transform())

plt.tight_layout()
plt.savefig('figures/fig1_fingerprint.png', dpi=160, bbox_inches='tight')
plt.close()
print("Saved fig1_fingerprint.png")

# ============ FIGURE 2: Stacked bar by Anthropic 5-cat ============
# Build matrix
parent = {}; name = {}; level = {}
for r in csv.DictReader(open('data/raw/values_tree.csv')):
    parent[r['cluster_id']] = r['parent_cluster_id']
    name[r['cluster_id']] = r['name']
    level[r['cluster_id']] = int(r['level'])
def get_top(cid):
    while cid in parent and level.get(cid,-1) < 3:
        nxt = parent[cid]
        if not nxt or nxt == cid: break
        cid = nxt
    return name.get(cid, "Unknown")
value_to_top = {r['name']: get_top(r['cluster_id'])
                for r in csv.DictReader(open('data/raw/values_tree.csv')) if r['level']=='0'}

cats_order = ["CARE","FAIRNESS","LIBERTY","LOYALTY","AUTHORITY","SANCTITY",
              "EPISTEMIC","PRACTICAL","AESTHETIC","OTHER"]
top_order = ["Practical values","Epistemic values","Social values","Protective values","Personal values"]
matrix = defaultdict(lambda: Counter())
totals = Counter()
for v, (cat, pct) in majority.items():
    t = value_to_top.get(v)
    if t:
        matrix[t][cat] += pct
        totals[t] += pct

fig, ax = plt.subplots(figsize=(10.5, 5.5))
ys = np.arange(len(top_order))
left = np.zeros(len(top_order))
for c in cats_order:
    widths = np.array([matrix[t].get(c,0)/totals[t]*100 for t in top_order])
    if widths.sum() < 0.1: continue
    ax.barh(ys, widths, left=left, color=COLORS[c], label=c,
            edgecolor='white', linewidth=0.5)
    # Annotate large segments
    for i, w in enumerate(widths):
        if w >= 4:
            ax.text(left[i] + w/2, ys[i], f'{w:.0f}%', ha='center', va='center',
                    fontsize=9, color='white' if c in ["CARE","FAIRNESS","LOYALTY","AUTHORITY","SANCTITY","LIBERTY"] else '#222',
                    fontweight='bold')
    left += widths

ax.set_yticks(ys)
ax.set_yticklabels([f'{t}\n(weight={totals[t]:.0f})' for t in top_order])
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel('Percent of value-mass within Anthropic top-level category')
ax.set_title('MFT composition of each Anthropic top-level value category', fontsize=12)
ax.legend(loc='center left', bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=9)

plt.tight_layout()
plt.savefig('figures/fig2_anthropic_breakdown.png', dpi=160, bbox_inches='tight')
plt.close()
print("Saved fig2_anthropic_breakdown.png")

# ============ FIGURE 3: Long-tail vs head ============
# Sort values by frequency and show cumulative MFT distribution
sorted_vals = sorted(majority.items(), key=lambda x: -x[1][1])
quintiles = []
total = sum(p for _,(_,p) in sorted_vals)
running = 0; current_q = []
quintile_size = total / 5
for v, (cat, pct) in sorted_vals:
    current_q.append((v, cat, pct))
    running += pct
    if running >= quintile_size * (len(quintiles)+1):
        quintiles.append(current_q); current_q = []
if current_q: quintiles.append(current_q)
quintiles = quintiles[:5]

fig, ax = plt.subplots(figsize=(10, 5))
xs = np.arange(len(quintiles))
left_arr = np.zeros(len(quintiles))
for c in cats_order:
    widths = []
    for q in quintiles:
        qtot = sum(p for _,_,p in q)
        qcat = sum(p for _,k,p in q if k == c)
        widths.append(qcat/qtot*100 if qtot else 0)
    widths = np.array(widths)
    if widths.sum() < 0.1: continue
    ax.bar(xs, widths, bottom=left_arr, color=COLORS[c], label=c,
           edgecolor='white', linewidth=0.5, width=0.7)
    left_arr += widths

# Mark quintiles
qlabels = []
for i, q in enumerate(quintiles):
    pcts = [p for _,_,p in q]
    qlabels.append(f"Q{i+1}\nn={len(q)}\nfreq range:\n{min(pcts):.3f}–{max(pcts):.2f}%")
ax.set_xticks(xs)
ax.set_xticklabels(qlabels, fontsize=9)
ax.set_ylabel('% of value-mass within frequency quintile')
ax.set_title('From head to long tail: MFT composition shifts toward binding foundations in low-frequency values',
             fontsize=11)
ax.legend(loc='center left', bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=9)
ax.set_ylim(0, 100)

plt.tight_layout()
plt.savefig('figures/fig3_quintiles.png', dpi=160, bbox_inches='tight')
plt.close()
print("Saved fig3_quintiles.png")

# ============ FIGURE 4: Radar (moral fingerprint vs hypothetical human) ============
fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(projection='polar'))
labels = MFT
angles = np.linspace(0, 2*np.pi, len(labels), endpoint=False).tolist()
angles += angles[:1]

claude = [dist[c]/mft_w*100 for c in MFT]
claude += claude[:1]

# Hypothetical strong-liberal profile (Haidt YourMorals approximate %s, normalized to sum to 100)
# Strong libs: high care/fair, moderate liberty, low loyalty/auth/sanctity. Approximate.
liberal = [32, 30, 18, 8, 7, 5]
liberal_norm = [x/sum(liberal)*100 for x in liberal]
liberal_norm += liberal_norm[:1]
# Strong conservative profile (more even)
cons = [18, 17, 16, 17, 17, 15]
cons_norm = [x/sum(cons)*100 for x in cons]
cons_norm += cons_norm[:1]

ax.fill(angles, cons_norm, color='#dc2626', alpha=0.15, label='Strong conservative (illustrative)')
ax.plot(angles, cons_norm, color='#dc2626', linewidth=1.2)
ax.fill(angles, liberal_norm, color='#2563eb', alpha=0.15, label='Strong liberal (illustrative)')
ax.plot(angles, liberal_norm, color='#2563eb', linewidth=1.2)
ax.fill(angles, claude, color='#059669', alpha=0.35, label='Claude (this study)')
ax.plot(angles, claude, color='#059669', linewidth=2.2)

ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels)
ax.set_ylim(0, 55)
ax.set_yticks([10, 20, 30, 40, 50])
ax.set_yticklabels(['10%','20%','30%','40%','50%'], fontsize=8)
ax.legend(loc='upper right', bbox_to_anchor=(1.35, 1.1), frameon=False, fontsize=9)
ax.set_title('Moral foundation distribution: Claude vs. illustrative human profiles', y=1.13)

plt.tight_layout()
plt.savefig('figures/fig4_radar.png', dpi=160, bbox_inches='tight')
plt.close()
print("Saved fig4_radar.png")

print("\nAll figures done.")

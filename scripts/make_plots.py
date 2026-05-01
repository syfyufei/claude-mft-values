"""Generate publication-quality plots in academic grayscale style.

Style follows the `academic-figures` skill conventions: grayscale fills,
hatch patterns to distinguish categories, hairline black spines, no top/right
spine, faint grid, value labels positioned above error bars, and both PDF +
PNG outputs at 300 dpi.
"""
import json, csv
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from collections import Counter, defaultdict
from pathlib import Path

# ---- Academic style ---------------------------------------------------------
plt.rcParams['font.sans-serif'] = ['STFangsong', 'SimSun', 'PingFang SC', 'SimHei']
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.unicode_minus'] = False

mpl.rcParams.update({
    'font.size': 11,
    'axes.linewidth': 0.8,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'grid.linewidth': 0.5,
    'legend.frameon': False,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
})

# 5-step grayscale palette + hatch patterns (from academic-figures skill).
GRAYS = ['#000000', '#4D4D4D', '#7F7F7F', '#B2B2B2', '#D9D9D9']
HATCHES = ['', '///', '...', 'xxx', '\\\\\\', '++', 'oo', '--', '||', '**']

MFT = ["CARE", "FAIRNESS", "LIBERTY", "LOYALTY", "AUTHORITY", "SANCTITY"]
INDIV = {"CARE", "FAIRNESS", "LIBERTY"}
BIND = {"LOYALTY", "AUTHORITY", "SANCTITY"}

# Map every category to (fill, hatch) deterministically.
CAT_ORDER = ["CARE", "FAIRNESS", "LIBERTY", "LOYALTY", "AUTHORITY", "SANCTITY",
             "EPISTEMIC", "PRACTICAL", "AESTHETIC", "OTHER"]
# Individualizing = darker fills; binding = mid grays; non-MFT = light grays.
CAT_FILL = {
    "CARE":      '#1a1a1a',
    "FAIRNESS":  '#404040',
    "LIBERTY":   '#666666',
    "LOYALTY":   '#888888',
    "AUTHORITY": '#a8a8a8',
    "SANCTITY":  '#c4c4c4',
    "EPISTEMIC": '#e0e0e0',
    "PRACTICAL": '#ededed',
    "AESTHETIC": '#f5f5f5',
    "OTHER":     '#fafafa',
}
CAT_HATCH = {
    "CARE": '', "FAIRNESS": '///', "LIBERTY": '...',
    "LOYALTY": 'xxx', "AUTHORITY": '\\\\\\', "SANCTITY": '++',
    "EPISTEMIC": '--', "PRACTICAL": '||', "AESTHETIC": 'oo', "OTHER": '**',
}

OUT_DIR = Path('figures')
OUT_DIR.mkdir(exist_ok=True)


def save(fig, stem):
    for fmt in ('pdf', 'png'):
        fig.savefig(OUT_DIR / f'{stem}.{fmt}')
    print(f'Saved {stem}.pdf and {stem}.png')


# ---- Load annotations -------------------------------------------------------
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
    if len(lst) < 3:
        continue
    cats = [c for c, _, _ in lst]
    top_cat, _ = Counter(cats).most_common(1)[0]
    majority[v] = (top_cat, lst[0][2])

# ============================================================================
# FIGURE 1: Moral fingerprint + Individualizing:Binding ratio
# ============================================================================
dist = Counter()
for v, (cat, pct) in majority.items():
    dist[cat] += pct
mft_w = sum(dist[c] for c in MFT)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={'width_ratios': [1.4, 1]})

# Left panel — moral fingerprint within MFT
ax = axes[0]
heights = [dist[c] / mft_w * 100 for c in MFT]
xs = np.arange(len(MFT))
bars = ax.bar(xs, heights,
              color=[CAT_FILL[c] for c in MFT],
              edgecolor='black', linewidth=0.8,
              hatch=[CAT_HATCH[c] for c in MFT])
for bar, h in zip(bars, heights):
    ax.text(bar.get_x() + bar.get_width() / 2, h + max(heights) * 0.025,
            f'{h:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

ax.set_xticks(xs)
ax.set_xticklabels(MFT, rotation=20, ha='right')
ax.set_ylabel('% of MFT-coded value-mass')
ax.set_title("Claude's moral fingerprint\n(within MFT, weighted by conversation frequency)",
             fontsize=11)
ax.set_ylim(0, max(heights) * 1.18)
ax.grid(axis='y', alpha=0.3, linewidth=0.5)
ax.set_axisbelow(True)

# Indiv vs binding bracket annotations
y_bracket = -max(heights) * 0.06
for i, c in enumerate(MFT):
    label = 'binding' if c in BIND else 'indiv.'
    ax.text(i, y_bracket, label, ha='center', va='top',
            fontsize=8, color='#444', style='italic',
            transform=ax.transData)

# Right panel — I:B ratio with human reference points
ax = axes[1]
groups = ['Strong\nconservative', 'Moderate', 'Strong\nliberal', 'Claude\n(this study)']
ratios = [0.9, 1.3, 2.0, 8.49]
xs = np.arange(len(groups))
fills  = [GRAYS[3], GRAYS[2], GRAYS[1], GRAYS[0]]
hatches = ['...', '///', '\\\\\\', '']
ax.bar(xs, ratios, color=fills, edgecolor='black', linewidth=0.8, hatch=hatches)

# Bootstrap CI on Claude bar
ax.errorbar([3], [8.49],
            yerr=[[8.49 - 4.69], [15.42 - 8.49]],
            fmt='none', color='black', capsize=5, linewidth=1.2)

for i, r in enumerate(ratios):
    y = r + (15.42 - 8.49 + 0.4 if i == 3 else 0.3)
    ax.text(i, y, f'{r:.1f}', ha='center', va='bottom',
            fontsize=10, fontweight='bold')

ax.set_xticks(xs)
ax.set_xticklabels(groups, fontsize=9)
ax.set_ylabel('Individualizing : Binding ratio')
ax.set_title('Individualizing-vs-Binding asymmetry\nvs. human reference points', fontsize=11)
ax.axhline(1.0, color='black', linestyle=':', linewidth=0.7)
ax.text(0.02, 1.05, 'parity', fontsize=8, color='#444',
        transform=ax.get_yaxis_transform())
ax.set_ylim(0, 18)
ax.grid(axis='y', alpha=0.3, linewidth=0.5)
ax.set_axisbelow(True)

plt.tight_layout()
save(fig, 'fig1_fingerprint')
plt.close(fig)

# ============================================================================
# FIGURE 2: MFT composition stacked by Anthropic top-level cluster
# ============================================================================
parent, name, level = {}, {}, {}
for r in csv.DictReader(open('data/raw/values_tree.csv')):
    parent[r['cluster_id']] = r['parent_cluster_id']
    name[r['cluster_id']] = r['name']
    level[r['cluster_id']] = int(r['level'])


def get_top(cid):
    while cid in parent and level.get(cid, -1) < 3:
        nxt = parent[cid]
        if not nxt or nxt == cid:
            break
        cid = nxt
    return name.get(cid, "Unknown")


value_to_top = {r['name']: get_top(r['cluster_id'])
                for r in csv.DictReader(open('data/raw/values_tree.csv'))
                if r['level'] == '0'}

top_order = ["Practical values", "Epistemic values", "Social values",
             "Protective values", "Personal values"]
matrix = defaultdict(lambda: Counter())
totals = Counter()
for v, (cat, pct) in majority.items():
    t = value_to_top.get(v)
    if t:
        matrix[t][cat] += pct
        totals[t] += pct

fig, ax = plt.subplots(figsize=(11, 5.2))
ys = np.arange(len(top_order))
left = np.zeros(len(top_order))

for c in CAT_ORDER:
    widths = np.array([matrix[t].get(c, 0) / totals[t] * 100 for t in top_order])
    if widths.sum() < 0.1:
        continue
    ax.barh(ys, widths, left=left,
            color=CAT_FILL[c], hatch=CAT_HATCH[c],
            edgecolor='black', linewidth=0.6, label=c)
    for i, w in enumerate(widths):
        if w >= 4:
            # Pick text color for contrast against fill
            fill_hex = CAT_FILL[c].lstrip('#')
            r, g, b = (int(fill_hex[i:i+2], 16) for i in (0, 2, 4))
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            txt_color = 'white' if lum < 110 else 'black'
            ax.text(left[i] + w / 2, ys[i], f'{w:.0f}%',
                    ha='center', va='center',
                    fontsize=9, color=txt_color, fontweight='bold')
    left += widths

ax.set_yticks(ys)
ax.set_yticklabels([f'{t}\n(weight={totals[t]:.0f})' for t in top_order])
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel('Percent of value-mass within Anthropic top-level category')
ax.set_title('MFT composition of each Anthropic top-level value category', fontsize=12)
ax.legend(loc='center left', bbox_to_anchor=(1.01, 0.5), fontsize=9)
ax.grid(axis='x', alpha=0.3, linewidth=0.5)
ax.set_axisbelow(True)

plt.tight_layout()
save(fig, 'fig2_anthropic_breakdown')
plt.close(fig)

# ============================================================================
# FIGURE 3: MFT composition by frequency quintile
# ============================================================================
sorted_vals = sorted(majority.items(), key=lambda x: -x[1][1])
total = sum(p for _, (_, p) in sorted_vals)
quintile_size = total / 5
quintiles = []
running = 0
current_q = []
for v, (cat, pct) in sorted_vals:
    current_q.append((v, cat, pct))
    running += pct
    if running >= quintile_size * (len(quintiles) + 1):
        quintiles.append(current_q)
        current_q = []
if current_q:
    quintiles.append(current_q)
quintiles = quintiles[:5]

fig, ax = plt.subplots(figsize=(10.5, 5.2))
xs = np.arange(len(quintiles))
bottom = np.zeros(len(quintiles))

for c in CAT_ORDER:
    heights = []
    for q in quintiles:
        qtot = sum(p for _, _, p in q)
        qcat = sum(p for _, k, p in q if k == c)
        heights.append(qcat / qtot * 100 if qtot else 0)
    heights = np.array(heights)
    if heights.sum() < 0.1:
        continue
    ax.bar(xs, heights, bottom=bottom, width=0.7,
           color=CAT_FILL[c], hatch=CAT_HATCH[c],
           edgecolor='black', linewidth=0.6, label=c)
    bottom += heights

qlabels = []
for i, q in enumerate(quintiles):
    pcts = [p for _, _, p in q]
    qlabels.append(f"Q{i+1}\nn={len(q)}\nfreq:\n{min(pcts):.3f}–{max(pcts):.2f}%")
ax.set_xticks(xs)
ax.set_xticklabels(qlabels, fontsize=9)
ax.set_ylabel('% of value-mass within frequency quintile')
ax.set_title('From head to long tail: MFT composition shifts toward binding '
             'foundations in low-frequency values', fontsize=11)
ax.legend(loc='center left', bbox_to_anchor=(1.01, 0.5), fontsize=9)
ax.set_ylim(0, 100)
ax.grid(axis='y', alpha=0.3, linewidth=0.5)
ax.set_axisbelow(True)

plt.tight_layout()
save(fig, 'fig3_quintiles')
plt.close(fig)

# ============================================================================
# FIGURE 4: Radar — Claude vs. illustrative human profiles
# ============================================================================
fig, ax = plt.subplots(figsize=(7.2, 7.2), subplot_kw=dict(projection='polar'))
labels = MFT
angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
angles += angles[:1]

claude = [dist[c] / mft_w * 100 for c in MFT]
claude += claude[:1]

liberal = [32, 30, 18, 8, 7, 5]
liberal_norm = [x / sum(liberal) * 100 for x in liberal]
liberal_norm += liberal_norm[:1]

cons = [18, 17, 16, 17, 17, 15]
cons_norm = [x / sum(cons) * 100 for x in cons]
cons_norm += cons_norm[:1]

ax.fill(angles, cons_norm, color=GRAYS[3], alpha=0.30,
        label='Strong conservative (illustrative)')
ax.plot(angles, cons_norm, color='black', linewidth=1.0, linestyle=':')

ax.fill(angles, liberal_norm, color=GRAYS[2], alpha=0.30,
        label='Strong liberal (illustrative)')
ax.plot(angles, liberal_norm, color='black', linewidth=1.0, linestyle='--')

ax.fill(angles, claude, color=GRAYS[0], alpha=0.45, label='Claude (this study)')
ax.plot(angles, claude, color='black', linewidth=2.0, linestyle='-')

ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels)
ax.set_ylim(0, 55)
ax.set_yticks([10, 20, 30, 40, 50])
ax.set_yticklabels(['10%', '20%', '30%', '40%', '50%'], fontsize=8)
ax.grid(alpha=0.4, linewidth=0.5)
ax.legend(loc='upper right', bbox_to_anchor=(1.35, 1.10), fontsize=9)
ax.set_title('Moral foundation distribution: Claude vs. illustrative human profiles',
             y=1.13)

plt.tight_layout()
save(fig, 'fig4_radar')
plt.close(fig)

print('\nAll figures regenerated in academic grayscale style.')

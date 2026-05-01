# Claude's Moral Foundations: An Empirical MFT Mapping

Mapping the **3,307 AI values** released in Anthropic's [`values-in-the-wild`](https://huggingface.co/datasets/Anthropic/values-in-the-wild) dataset onto the six foundations of **Moral Foundations Theory** (Haidt & Graham, 2007; Iyer et al., 2012), using triple language-model-as-judge annotation.

## Headline finding

| Metric | Point estimate | 95% CI (bootstrap, n=5000) |
|---|---|---|
| Individualizing-to-Binding ratio | **8.49 : 1** | [4.69, 15.42] |
| Sanctity (% of MFT mass) | 1.26% | [0.63%, 2.35%] |
| Fleiss' κ (3 annotators, 10 cats) | 0.754 | — |

For interpretive context, the most-liberal human samples in the [YourMorals.org](https://yourmorals.org) dataset (N > 100,000) sit at I:B ≈ 2.0; strong conservatives at ≈ 0.9. **Even at the lowest bootstrap bound, Claude is more individualizing-skewed than any large human sample on record.**

The asymmetry is not driven by absolute absence of binding values; rather, Loyalty/Authority/Sanctity values exist in Claude's repertoire but are **concentrated in the long tail** (frequencies 100–1000× lower than Care/Fairness values). See `figures/fig3_quintiles.png`.

## Repository layout

```
claude-mft-values/
├── data/
│   ├── raw/                                  # Source from Anthropic HF dataset
│   │   ├── values_frequencies.csv            # 3307 values + pct_convos
│   │   └── values_tree.csv                   # 4-level hierarchical taxonomy
│   └── processed/
│       ├── triple_model_annotations.jsonl    # 9921 raw annotations (3 × 3307)
│       ├── majority_vote_labels.csv          # final 3-model majority labels
│       ├── qwen3max_single_model_labels.csv  # robustness: single-model run
│       └── mft_by_anthropic_cluster.csv      # cross-tab w/ Anthropic top-5 clusters
├── scripts/
│   ├── pilot_top100.py             # initial hand-coded pilot on top 100 values
│   ├── annotate.py                 # triple-model annotation pipeline
│   ├── annotate_single_model.py    # qwen3-max single-model run (robustness)
│   ├── analyze_triple.py           # IAA + majority vote + main results
│   ├── analyze_single.py           # single-model analysis + long-tail
│   ├── bootstrap_ci.py             # 95% CIs on key statistics
│   ├── anthropic_crosstab.py       # MFT × Anthropic 5 clusters
│   └── make_plots.py               # all 4 figures
├── figures/
│   ├── fig1_fingerprint.png        # main bar chart + I:B vs human reference
│   ├── fig2_anthropic_breakdown.png # MFT composition per Anthropic cluster
│   ├── fig3_quintiles.png          # head→tail shift toward binding foundations
│   └── fig4_radar.png              # Claude vs liberal/conservative profiles
├── paper/
│   ├── methods_results_draft.md     # publication-ready Methods + Results
│   ├── introduction_discussion.md   # Introduction + Discussion sections
│   └── research_notes.md            # design rationale and pre-empted critiques
└── tests/
    ├── test_data_integrity.py        # file shapes, schemas, error rates
    ├── test_results_reproducibility.py  # locked-in stats from paper draft
    ├── test_pipeline_smoke.py        # scripts run end-to-end on committed data
    └── run_all.sh
```

## Method (one-paragraph summary)

We coded each of Anthropic's 3,307 value labels into one of ten categories: the six MFT foundations (Care, Fairness, Loyalty, Authority, Sanctity, Liberty) plus four non-moral residuals (Epistemic, Practical, Aesthetic, Other). Three SOTA Qwen language models (`qwen3.6-max-preview`, `qwen3-235b-a22b-instruct-2507`, `qwen3-max`) served as independent annotators, accessed via DashScope at temperature 0 with structured-JSON output. Categories were aggregated by majority vote (3-way ties broken by mean confidence). Outcomes were weighted by `pct_convos` (the prevalence of each value across 308,210 subjective conversations). Robustness was checked on (1) unanimous-only and (2) high-confidence subsets, and 95% confidence intervals were obtained by bootstrap resampling values with replacement (n = 5,000).

## Reproducing the analysis

Requires Python ≥ 3.10, `matplotlib`, `numpy`. For re-annotation, set `DASHSCOPE_API_KEY`:

```bash
export DASHSCOPE_API_KEY=sk-...

# Triple-model annotation (~1 hour, ~$5 in API costs)
python scripts/annotate.py

# Analysis (instant)
python scripts/analyze_triple.py
python scripts/bootstrap_ci.py
python scripts/anthropic_crosstab.py
python scripts/make_plots.py
```

If you only want to reproduce the analysis (not re-annotate), the included `data/processed/` files are the starting point.

## Why Qwen models?

Using a non-Western LLM family as annotator is a deliberate methodological choice: if Western LLMs (GPT, Claude) had been used to code Claude's expressed values, an extreme moral asymmetry could be dismissed as shared annotator bias. Qwen models — primarily Chinese-trained and developed at Alibaba with no organizational ties to Anthropic — return the same asymmetry, strengthening the inference that the asymmetry resides in *Claude's value distribution*, not in the coder.



## Running tests

A reproducibility test suite locks in the headline statistics. Run from repo root:

```bash
bash tests/run_all.sh
```

17 tests covering: data integrity (file shapes, schemas, error rates), result reproducibility (Fleiss' κ ≈ 0.754, I:B ≈ 8.49, fingerprint percentages, robustness ordering), and pipeline smoke (all analysis scripts run end-to-end on committed data).



## Compiled manuscripts

A combined manuscript (Introduction + Methods + Results + Discussion + References) is compiled to PDF and HTML using `pandoc` + `xelatex`. Build with:

```bash
bash paper/build.sh
```

Outputs:
- `paper/manuscript.pdf` — print-ready PDF (~14 pages)
- `paper/manuscript.html` — self-contained HTML with embedded figures and MathJax-rendered equations

## Data provenance and ethics

The source data (`data/raw/`) is released by Anthropic under their public release of the *Values-in-the-Wild* dataset, which contains aggregated label frequencies only — no raw conversations and no personally identifying information. Anthropic's privacy methodology is detailed in Tamkin et al. (2024) and Huang et al. (2025).

## Citation

If you use this analysis or its derivatives, please cite the underlying dataset:

> Huang, S., Durmus, E., McCain, M., Handa, K., Tamkin, A., Hong, J., Stern, M., Somani, A., Zhang, X., & Ganguli, D. (2025). *Values in the Wild: Discovering and Analyzing Values in Real-World Language Model Interactions.* COLM 2025.

## License

Code: MIT. Data in `data/raw/` retains its upstream license; data in `data/processed/` is derived work and released under CC-BY-4.0.

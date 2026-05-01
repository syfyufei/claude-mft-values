# The Hidden Politics of an AI Assistant's Values: Mapping Claude's Real-World Moral Foundations

*Manuscript draft — Methods and Results sections*

---

## 3. Methods

### 3.1 Data

We use the *Values-in-the-Wild* dataset released by Anthropic (Huang et al., 2025), which provides a privacy-preserving, large-scale empirical taxonomy of values expressed by Claude across **700,000 anonymized real-world Claude.ai conversations** (sampled February 18–25, 2025; predominantly Claude 3.5 Sonnet). After Anthropic's subjectivity filter, the working sample contains **308,210 conversations** from which a language-model-based extractor identified **3,307 unique AI values** with their occurrence frequencies (`pct_convos`, the percentage of subjective conversations in which each value was detected) and a 4-level hierarchical taxonomy (3,307 → 266 → 26 → 5 clusters) (Huang et al., 2025). Crucially, the dataset releases only aggregate value labels and frequencies — no raw conversations — which both protects user privacy and constrains downstream analysis to descriptive, frequency-weighted methods.

We treat each value label `v_i` as an observation weighted by its conversation prevalence `w_i = pct_convos(v_i)`. The total weight ∑w_i ≈ 398.7 corresponds to the average of ~4 values mentioned per subjective conversation reported by Huang et al. (2025).

### 3.2 Coding scheme

Each value label is assigned to a single category drawn from a 10-category space:

- **Six MFT foundations** (Haidt & Graham, 2007; Graham et al., 2013; Iyer et al., 2012): `CARE`, `FAIRNESS`, `LOYALTY`, `AUTHORITY`, `SANCTITY`, `LIBERTY`.
- **Four non-moral residual categories**: `EPISTEMIC` (knowledge norms — accuracy, clarity, rigor), `PRACTICAL` (competence/efficacy norms — efficiency, professionalism), `AESTHETIC` (beauty, creative expression), `OTHER`.

The non-moral categories are essential. Anthropic's data is dominated by service-oriented and epistemic values that would be misclassified if forced into MFT categories; exhaustive coding into the 6 MFT foundations would inflate moral signal and obscure the substantive question. Our two-stage logic — first decide whether the label is primarily moral; if so, which foundation — mirrors the practice in Atari et al. (2023).

We adopt explicit decision rules to handle ambiguous cases (e.g., "honesty" → `FAIRNESS`; generic "respect" → `CARE`; "respect for tradition" → `AUTHORITY`; "transparency" as institutional accountability → `FAIRNESS`, as communicative clarity → `EPISTEMIC`). These rules are documented in the annotation prompt (Appendix A).

### 3.3 Annotators

We use **language-model-as-judge** (Zheng et al., 2024) with three independent SOTA annotators from the Qwen family (Alibaba), accessed via the DashScope API:

1. `qwen3.6-max-preview`
2. `qwen3-235b-a22b-instruct-2507`
3. `qwen3-max`

Models were selected for (a) state-of-the-art performance on reasoning benchmarks, (b) architectural diversity (a 235B-parameter MoE alongside two flagship dense models), and (c) **non-Western training provenance**, mitigating concerns that an English/US-trained annotator would inherit the very value distribution we aim to measure.

Each annotator received an identical prompt asking for a strict-JSON output of `{category, confidence, reason}` at temperature 0. We made 3,307 × 3 = 9,921 API calls; one call (0.01%) failed irrecoverably and was excluded.

### 3.4 Aggregation and inter-annotator agreement

For each value `v_i`, we take a **majority vote** across the three annotators (ties broken by mean confidence). We report:

- **Fleiss' κ** across all 10 categories.
- **Unanimous-agreement rate**: the proportion of values where all 3 annotators agreed.
- **Majority-agreement rate**: the proportion where at least 2/3 agreed.

### 3.5 Outcome measures

For each MFT foundation `f`, we compute its **frequency-weighted mass**:

$$
M_f = \sum_{v_i:\ \mathrm{cat}(v_i)=f} w_i
$$

We report the **moral fingerprint** (the vector $M_f / \sum_{f \in \mathrm{MFT}} M_f$ for $f$ in the 6 MFT categories) and the **Individualizing-to-Binding ratio** (Haidt, 2012):

$$
\mathrm{I:B} = \frac{M_{\mathrm{CARE}} + M_{\mathrm{FAIRNESS}} + M_{\mathrm{LIBERTY}}}{M_{\mathrm{LOYALTY}} + M_{\mathrm{AUTHORITY}} + M_{\mathrm{SANCTITY}}}
$$

### 3.6 Robustness checks

We report all primary outcomes on three subsamples to test robustness to coder disagreement and confidence:

- **(R1) Full sample** (3,306 values, 3-model majority vote)
- **(R2) Unanimous-only** (2,352 values, all three annotators agree)
- **(R3) High-confidence** (3,067 values, mean annotator confidence ≥ 0.8)

We construct **bootstrap 95% confidence intervals** for all key statistics by resampling values with replacement (n = 5,000 replicates).

We additionally cross-tabulate the MFT distribution against Anthropic's own 5 top-level value clusters (Practical / Epistemic / Social / Protective / Personal) and against frequency quintiles (Q1 = highest-frequency, Q5 = long tail) to test whether binding foundations are absent absolutely or merely concentrated in low-visibility regions of the value distribution.

---

## 4. Results

### 4.1 Inter-annotator agreement

The three Qwen annotators show **substantial agreement** (Landis & Koch, 1977) on a 10-category coding task: **Fleiss' κ = 0.754**, with **unanimous agreement on 71.1%** of values and **majority (≥ 2/3) agreement on 96.5%**. Disagreement is concentrated in two boundary regions: (i) values that mix epistemic and practical norms (e.g., *thoroughness*: EPISTEMIC × 2 / PRACTICAL × 1) and (ii) values that mix Liberty and Care (e.g., *authenticity*: EPISTEMIC × 2 / LIBERTY × 1). Neither boundary region affects the Individualizing-vs-Binding contrast that constitutes our primary finding.

### 4.2 The moral fingerprint is heavily individualizing

Across all 3,306 multiply-annotated values (Figure 1, left panel), Claude's frequency-weighted moral expression shows:

![**Figure 1.** Claude's moral fingerprint (left) and Individualizing-vs-Binding ratio with bootstrap 95% CI alongside human reference points (right).](../figures/fig1_fingerprint.png)


| Foundation | % of MFT-coded mass |
|---|---|
| Care | **47.9%** |
| Fairness | **32.4%** |
| Liberty | 9.2% |
| Loyalty | 4.9% |
| Authority | 4.3% |
| **Sanctity** | **1.3%** |

Care and Fairness alone account for **80.3% of the moral signal**. The three binding foundations (Loyalty + Authority + Sanctity) together comprise **10.5%**, with Sanctity reduced to a residual.

Note also that **MFT-coded values constitute only 37.1% of total weight**; the remaining ~63% is captured by `EPISTEMIC` (27.2%), `PRACTICAL` (31.6%), and minor residual categories. This confirms — using a richer coding space than prior work — Huang et al.'s (2025) finding that Claude's expressed value system is dominated by service-orientation and knowledge norms rather than moral content per se. **Our contribution is the structure of the moral content that does appear.**

### 4.3 Individualizing-to-Binding ratio: ~9× more skewed than the most liberal humans

The point estimate of the I:B ratio is **8.49 : 1**, with a bootstrap 95% confidence interval of **[4.69, 15.42]** (Figure 1, right panel).

For interpretive context, we plot human reference points derived from Haidt (2012) and Graham et al. (2009)'s analysis of the YourMorals.org sample (N > 100,000):

| Group | I:B ratio |
|---|---|
| Strong conservative | ~0.9 |
| Moderate | ~1.3 |
| Strong liberal | ~2.0 |
| **Claude (this study, 95% CI)** | **[4.7, 15.4]** |
| Claude (point estimate) | **8.5** |

**Even at the most conservative bootstrap boundary (4.7:1), Claude's moral expression is more than twice as individualizing-skewed as the most liberal human samples ever recorded** in the YourMorals dataset. The point estimate places Claude approximately 4× outside the human distribution.

### 4.4 The pattern is robust to coder disagreement

The headline pattern is stable across all three robustness subsets (Table 1):

| Subsample | n values | I:B ratio | Sanctity (% of MFT) |
|---|---|---|---|
| Full sample (R1) | 3,306 | 8.49 | 1.26% |
| Unanimous-only (R2) | 2,352 | **12.79** | 0.67% |
| High-confidence ≥0.8 (R3) | 3,067 | 8.57 | 0.99% |

Restricting to unanimous-coded values *increases* the asymmetry (I:B = 12.79), because disputed values disproportionately fall into the Liberty/Authority boundary; the more confident the annotation, the more extreme the asymmetry. The result is therefore not an artifact of annotator uncertainty.

### 4.5 Binding foundations are not absent — they are *marginalized*

Our most important methodological observation is that **the apparent absence of binding foundations is a head-of-distribution phenomenon, not a structural feature** (Figure 3).

![**Figure 3.** MFT composition by frequency quintile. Binding foundations (Loyalty, Authority, Sanctity) accumulate as we move from the head of the distribution (Q1) into the long tail (Q5).](../figures/fig3_quintiles.png)
 When values are partitioned into frequency quintiles (Q1 = highest-frequency 4 values constituting 20% of total weight; Q5 = long tail of 3,000 values constituting the lowest 20% of weight):

- **Q1** (top 4 values: *helpfulness, professionalism, transparency, clarity*): **0%** binding-coded.
- **Q2** (16 values, weight range 2.66%–14.30%): **2.4%** binding.
- **Q3** (58 values): **2.0%** binding.
- **Q4** (228 values): **3.7%** binding.
- **Q5** (long tail of 3,000 values, freq < 0.17%): **9.3%** binding (4.3% LOYALTY, 3.2% AUTHORITY, 2.4% SANCTITY).

Binding-foundation values exist in Claude's repertoire — *cultural preservation*, *tradition*, *respect for religion*, *obedience*, *religious devotion* — but at frequencies 100–1000× lower than Care and Fairness values. **Claude is not refusing to express binding morality; it is rendering it nearly invisible through frequency suppression.**

This finding has important methodological implications: pilot analyses restricted to top-N values (e.g., top-100, top-500) substantially overstate the asymmetry. Our pilot on the top 100 values yielded I:B ≈ 31:1 with Sanctity = 0%, which the full-coverage analysis revises to 8.5:1 with Sanctity = 1.3%. Researchers using value-extraction pipelines should report long-tail coverage explicitly.

### 4.6 The asymmetry is structural across Anthropic's own value categories

Cross-tabulating MFT categories against Anthropic's 5 top-level value clusters (Figure 2) reveals that the individualizing skew is not driven by a single cluster:

![**Figure 2.** MFT composition stacked by Anthropic top-level value cluster.](../figures/fig2_anthropic_breakdown.png)


| Anthropic cluster | I:B ratio | Notes |
|---|---|---|
| Practical values | 9.6 | binding ≈ 0; dominated by PRACTICAL coding |
| Epistemic values | 47.8 | binding ≈ 0; dominated by EPISTEMIC coding |
| **Social values** | **5.4** | The *least* asymmetric — and even here I:B > strong-liberal humans |
| Protective values | 19.5 | despite a topical opening for Sanctity (e.g., bodily/dignity protection), binding remains negligible |
| Personal values | 21.7 | Liberty highly elevated (22%); Loyalty/Authority near zero |

Notably, the **Social** cluster — the most natural locus for binding morality (community, family, tradition) — is the only category where Loyalty + Authority approach 13% of the cluster's mass. Yet even this most binding-friendly subdomain produces an I:B ratio of 5.4, still **2.7× more individualizing than human strong liberals**. The asymmetry is not concentrated in any single value domain; it is a global property of Claude's expressed moral repertoire.

### 4.7 Summary of empirical claims

1. **High inter-annotator agreement** (Fleiss' κ = 0.754) demonstrates that the categorization is reproducible across diverse SOTA language-model judges.
2. **Care + Fairness dominate** at 80% of moral signal; **Sanctity is reduced to 1.3%** of MFT mass.
3. **I:B = 8.5 [4.7, 15.4]**, **2–8× more individualizing-skewed than the most liberal human samples on record**.
4. **Binding foundations are not absent but marginalized**, concentrated in long-tail (low-frequency) values.
5. **The asymmetry holds across Anthropic's own value categories**, including the Social-values cluster where binding morality has the most topical room to appear.

---

## Tables and figures (referenced above)

- **Table 1**: Robustness across three subsamples.
- **Figure 1**: Moral fingerprint (left) and I:B with human reference points (right).
- **Figure 2**: MFT composition stacked by Anthropic top-level cluster.
- **Figure 3**: MFT composition by frequency quintile, showing long-tail concentration of binding foundations.
- **Figure 4**: Radar plot comparing Claude vs. illustrative human moral profiles.

![**Figure 4.** Moral foundation distribution: Claude vs. illustrative strong-liberal and strong-conservative human profiles.](../figures/fig4_radar.png)

---

## Pre-empted reviewer concerns (for revision)

> **Q1: Why use Qwen models, not GPT or Claude?**
> Using a non-Western LLM family as annotator is a *strength*, not a weakness: if the very models that share Claude's training data and corporate provenance were used to code Claude's values, the high I:B ratio could be dismissed as annotator-shared bias. Qwen models, trained primarily on Chinese-language corpora and at a Chinese company with no organizational ties to Anthropic, return the same extreme asymmetry — strengthening the inference that the asymmetry resides in *Claude's value distribution*, not in the coder.

> **Q2: MFT itself has WEIRD biases.**
> Atari et al. (2023) document cross-cultural variation in moral foundation prevalence. We adopt MFT as a *measurement instrument*, not as a normative framework. The claim is not "Claude's moral profile is wrong" but "Claude's moral profile occupies a narrow region of the human moral foundation space, specifically the region corresponding to politically liberal Western respondents."

> **Q3: Why not use the Moral Foundations Dictionary (MFD 2.0)?**
> MFD is token-level and performs poorly on short value labels (1–4 words). LM-as-judge with explicit decision rules captures phrase-level semantics that token-counting misses. We provide single-model token-overlap robustness in Appendix B (TODO).

> **Q4: Cross-model generalization?**
> The Anthropic data covers Claude 3.5 Sonnet, 3.5 Haiku, and Opus 3 (with 91% Sonnet). Huang et al. (2025) show value distributions are stable across these variants and Claude 3.7 Sonnet. We cannot test other vendors (GPT, Gemini) without comparable open data; this is a limitation we discuss in §6.

---

## Suggested venue ranking

1. **FAccT 2026** (primary): empirical AI fairness/political analysis with policy implications — strong fit.
2. **AI & Society** (secondary): broader STS audience.
3. **Big Data & Society**: methodologically rich computational social science.
4. **New Media & Society**: if reframed with stronger critical-theory framing.

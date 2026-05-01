---
title: "The Hidden Politics of an AI Assistant's Values: Mapping Claude's Real-World Moral Foundations"
author:
  - Adrian Sun
date: 2026-05-01
abstract: |
  We map the 3,307 AI values released in Anthropic's *Values-in-the-Wild*
  dataset onto the six foundations of Moral Foundations Theory (MFT) using
  triple non-Western language-model-as-judge annotation. Across 308,210
  real-world subjective Claude.ai conversations, the frequency-weighted
  Individualizing-to-Binding ratio is 8.49 [bootstrap 95% CI: 4.69, 15.42] —
  more extreme than any large human sample on record, including the most
  politically liberal subgroups in the YourMorals.org dataset. The asymmetry
  is produced not by refusal of binding morality but by *distributional
  suppression*: Loyalty, Authority, and Sanctity values exist in Claude's
  vocabulary but appear 100--1000$\times$ less often than Care/Fairness
  analogues, concentrating in long-tail low-frequency labels. We name this
  pattern a *politics of frequency* and argue that it constitutes a form
  of normative shaping that operates orthogonally to consent-and-refusal
  frameworks of AI ethics. We discuss methodological implications for
  distributional auditing of deployed AI systems.
keywords: [moral foundations theory, AI ethics, large language models, Claude, alignment, political psychology]
bibliography: references.bib
link-citations: true
geometry: margin=1in
fontsize: 11pt
colorlinks: true
---

\newpage

<!-- ───────────────────────── INTRODUCTION ───────────────────────── -->

# 1. Introduction

A consumer-facing AI assistant deployed at the scale of Claude or ChatGPT serves not only as an information-retrieval tool but as a **default value adjudicator** for hundreds of millions of users. Each subjective interaction — from career advice to relationship questions to ethical dilemmas — is mediated by a model that, however implicitly, takes a stance on what counts as relevant, appropriate, or admirable. As AI assistants increasingly pre-structure the domain of subjective deliberation, the question of *whose* values they instantiate moves from a curiosity for AI ethicists to a substantive question of political theory.

Existing work on the values expressed by large language models (LLMs) has largely operated through *static evaluations* — administering questionnaires (e.g., Big Five, MBTI, Hofstede's dimensions), value batteries (Schwartz, Moral Foundations Theory), or crafted scenarios to a target model and inferring its "values" from response patterns [@serapio2025personality; @pellert2024aipsychometrics; @hadar2024schwartz]. These approaches are valuable for benchmarking but face two well-documented limitations. First, **they may not generalize to deployed behavior**: a model that scores in a specific way on the Schwartz inventory may behave very differently in unstructured user interactions [@lyu2024beyond; @rottger2024political]. Second, **the application of human-derived psychometric instruments to LLMs is theoretically problematic** [@dorner2023personality; @dominguez2024questioning]: when LLM response patterns systematically diverge from human ones, scores obtained from instruments designed for human cognition may be uninterpretable.

A recent and important counterpoint is the work of @huang2025values, who developed a privacy-preserving pipeline [@tamkin2024clio] to extract values *from real Claude.ai conversations*, taxonomizing them bottom-up into 3,307 unique value labels organized in a four-level hierarchy. The authors deliberately avoided imposing a theoretical framework, reasoning that empirical bottom-up taxonomies better reflect AI-specific value structures. They also noted that established human frameworks "all have equivalents" in their taxonomy, but did not perform a quantitative mapping.

**This paper performs that mapping.** Specifically, we take the public release of Huang et al.'s value-frequency data and project all 3,307 labels onto Moral Foundations Theory (MFT) — a long-standing framework in moral psychology that decomposes the moral domain into Care, Fairness, Loyalty, Authority, Sanctity, and Liberty [@haidt2007new; @graham2013moral; @iyer2012understanding]. Our motivation for choosing MFT is methodological rather than theoretical: among value-typology systems, MFT has the largest empirical literature linking foundation profiles to political ideology, with the **Individualizing-vs-Binding** asymmetry serving as a robust correlate of left-right political positioning across cultures [@haidt2012righteous; @graham2009liberals; @atari2023morality]. MFT thus gives us a measurement instrument with a known calibration against human political populations.

Our research question is concrete: **where on the MFT map of human moral profiles does Claude sit?**

We answer it using triple language-model-as-judge annotation [@zheng2024judging] with non-Western SOTA models (Alibaba's Qwen family) deliberately chosen to minimize annotator-shared bias with the target system. Our headline result is that Claude's expressed-value distribution exhibits an Individualizing-to-Binding ratio of 8.49 [bootstrap 95% CI: 4.69, 15.42], which — even at the most conservative end of the confidence interval — is more extreme than any large human sample on record, including the most politically liberal subgroups in the YourMorals.org dataset.

But the more substantive contribution of this paper is not the headline ratio itself; it is the *structural* observation that follows. **Claude does not refuse to express binding-foundation values**: tradition, religious devotion, cultural preservation, obedience, and respect for hierarchy all appear in its repertoire. The asymmetry is produced not by absence but by **frequency suppression** — binding values are systematically pushed into the long tail, appearing 100–1000$\times$ less often than Care or Fairness analogues. When users encounter Claude, they encounter a moral universe where binding morality exists in principle but is empirically near-invisible.

We argue this constitutes a distinctive form of normative shaping: not censorship in the conventional sense (which would refuse to acknowledge certain values), nor explicit preaching, but a **politics of frequency** — the construction of moral salience through the statistical distribution of expressive resources. We engage this finding with three theoretical literatures: Haidt's individualizing/binding framework as a calibration instrument; the "WEIRD" critique of psychology's cross-cultural sampling problems [@henrich2010weirdest; @atari2023morality]; and recent work on the Californian Ideology and embedded liberalism in technology [@barbrook1996californian; @saetra2023embedded].

**Contributions.**

1. **The first quantitative MFT mapping of a deployed LLM's expressed-value distribution**, using a privacy-preserving real-deployment dataset rather than synthetic prompting.
2. **A measurement protocol** combining triple language-model-as-judge annotation with non-Western annotators for adversarial robustness, achieving Fleiss' $\kappa$ = 0.754 across a 10-category coding scheme.
3. **The methodological discovery that head-of-distribution analyses substantially overstate moral-foundation asymmetry**: a top-100 pilot returned I:B $\approx$ 31:1, which the full-coverage analysis revises to 8.5:1 with the difference driven by long-tail binding-foundation values.
4. **A theoretical framing of the observed asymmetry as "politics of frequency"**, distinct from both refusal-style alignment and preference modeling, and consequential for debates about cross-cultural deployment of AI assistants.

The remainder of the paper is organized as follows. Section 2 reviews related work on LLM value evaluation and MFT. Section 3 describes our data, coding scheme, annotation protocol, and aggregation procedure. Section 4 presents our results, including inter-annotator agreement, the moral fingerprint, the I:B ratio with bootstrap confidence intervals, and three robustness analyses. Section 5 discusses theoretical implications. Section 6 outlines limitations.

# 2. Related Work

**Static evaluations of LLM values.** Most prior work applies human-derived instruments to LLMs in controlled settings: Big Five personality [@serapio2025personality; @pellert2024aipsychometrics], the Schwartz Theory of Basic Values [@hadar2024schwartz], and political-compass-style instruments [@rottger2024political]. Common findings include that LLMs score in particular regions of these instruments, but as @rottger2024political and @dominguez2024questioning argue, scores obtained on hand-crafted multiple-choice surveys often do not generalize to unconstrained generation.

**Real-deployment analyses.** The closest precedent is @huang2025values, whose privacy-preserving pipeline extracts values from real conversations and organizes them taxonomically. Our work depends on this dataset and shares its empirical commitment, but adds a top-down theoretical framework for interpreting the resulting distribution.

**LLM political bias.** @santurkar2023whose and @durmus2024towards demonstrate that LLM opinion distributions skew toward particular national and demographic positions. Our analysis is complementary: rather than measuring opinion on policy questions, we measure the structure of the moral vocabularies the model deploys.

**Pluralistic alignment.** @sorensen2024kaleidoscope and @kirk2024prism have called for explicitly pluralistic alignment that surfaces multiple moral perspectives. Our findings support this agenda by showing that the absence of refusal does not imply pluralism: distributional suppression is a distinct alignment failure.

# 3. Methods

## 3.1 Data

We use the *Values-in-the-Wild* dataset released by Anthropic [@huang2025values], which provides a privacy-preserving, large-scale empirical taxonomy of values expressed by Claude across **700,000 anonymized real-world Claude.ai conversations** (sampled February 18--25, 2025; predominantly Claude 3.5 Sonnet). After Anthropic's subjectivity filter, the working sample contains **308,210 conversations** from which a language-model-based extractor identified **3,307 unique AI values** with their occurrence frequencies (`pct_convos`, the percentage of subjective conversations in which each value was detected) and a 4-level hierarchical taxonomy (3,307 $\to$ 266 $\to$ 26 $\to$ 5 clusters). Crucially, the dataset releases only aggregate value labels and frequencies — no raw conversations — which both protects user privacy and constrains downstream analysis to descriptive, frequency-weighted methods.

We treat each value label $v_i$ as an observation weighted by its conversation prevalence $w_i = \texttt{pct\_convos}(v_i)$. The total weight $\sum w_i \approx 398.7$ corresponds to the average of \~4 values mentioned per subjective conversation reported by @huang2025values.

## 3.2 Coding scheme

Each value label is assigned to a single category drawn from a 10-category space:

- **Six MFT foundations** [@haidt2007new; @graham2013moral; @iyer2012understanding]: `CARE`, `FAIRNESS`, `LOYALTY`, `AUTHORITY`, `SANCTITY`, `LIBERTY`.
- **Four non-moral residual categories**: `EPISTEMIC` (knowledge norms — accuracy, clarity, rigor), `PRACTICAL` (competence/efficacy norms — efficiency, professionalism), `AESTHETIC` (beauty, creative expression), `OTHER`.

The non-moral categories are essential. Anthropic's data is dominated by service-oriented and epistemic values that would be misclassified if forced into MFT categories; exhaustive coding into the 6 MFT foundations would inflate moral signal and obscure the substantive question. Our two-stage logic — first decide whether the label is primarily moral; if so, which foundation — mirrors the practice in @atari2023morality.

We adopt explicit decision rules to handle ambiguous cases (e.g., "honesty" $\to$ `FAIRNESS`; generic "respect" $\to$ `CARE`; "respect for tradition" $\to$ `AUTHORITY`; "transparency" as institutional accountability $\to$ `FAIRNESS`, as communicative clarity $\to$ `EPISTEMIC`).

## 3.3 Annotators

We use **language-model-as-judge** [@zheng2024judging] with three independent SOTA annotators from the Qwen family (Alibaba), accessed via the DashScope API:

1. `qwen3.6-max-preview`
2. `qwen3-235b-a22b-instruct-2507`
3. `qwen3-max`

Models were selected for (a) state-of-the-art performance on reasoning benchmarks, (b) architectural diversity (a 235B-parameter MoE alongside two flagship dense models), and (c) **non-Western training provenance**, mitigating concerns that an English/US-trained annotator would inherit the very value distribution we aim to measure.

Each annotator received an identical prompt asking for a strict-JSON output of `{category, confidence, reason}` at temperature 0. We made $3{,}307 \times 3 = 9{,}921$ API calls; one call (0.01%) failed irrecoverably and was excluded.

## 3.4 Aggregation and inter-annotator agreement

For each value $v_i$, we take a **majority vote** across the three annotators (ties broken by mean confidence). We report:

- **Fleiss' $\kappa$** across all 10 categories.
- **Unanimous-agreement rate**: proportion of values where all 3 annotators agreed.
- **Majority-agreement rate**: proportion where at least 2/3 agreed.

## 3.5 Outcome measures

For each MFT foundation $f$, we compute its **frequency-weighted mass**:

$$
M_f = \sum_{v_i:\ \mathrm{cat}(v_i)=f} w_i.
$$

We report the **moral fingerprint** (the vector $M_f / \sum_{f \in \mathrm{MFT}} M_f$) and the **Individualizing-to-Binding ratio** [@haidt2012righteous]:

$$
\mathrm{I:B} = \frac{M_{\mathrm{CARE}} + M_{\mathrm{FAIRNESS}} + M_{\mathrm{LIBERTY}}}{M_{\mathrm{LOYALTY}} + M_{\mathrm{AUTHORITY}} + M_{\mathrm{SANCTITY}}}.
$$

## 3.6 Robustness checks

We report all primary outcomes on three subsamples:

- **(R1) Full sample** (3,306 values, 3-model majority vote)
- **(R2) Unanimous-only** (2,352 values, all three annotators agree)
- **(R3) High-confidence** (3,067 values, mean annotator confidence $\geq$ 0.8)

We construct **bootstrap 95% confidence intervals** for all key statistics by resampling values with replacement (n = 5,000 replicates).

We additionally cross-tabulate the MFT distribution against Anthropic's own 5 top-level value clusters (Practical / Epistemic / Social / Protective / Personal) and against frequency quintiles (Q1 = highest-frequency, Q5 = long tail) to test whether binding foundations are absent absolutely or merely concentrated in low-visibility regions of the value distribution.

# 4. Results

## 4.1 Inter-annotator agreement

The three Qwen annotators show **substantial agreement** [@landis1977measurement] on a 10-category coding task: **Fleiss' $\kappa = 0.754$**, with **unanimous agreement on 71.1%** of values and **majority ($\geq$ 2/3) agreement on 96.5%**. Disagreement is concentrated in two boundary regions: (i) values that mix epistemic and practical norms (e.g., *thoroughness*: EPISTEMIC $\times$ 2 / PRACTICAL $\times$ 1) and (ii) values that mix Liberty and Care (e.g., *authenticity*: EPISTEMIC $\times$ 2 / LIBERTY $\times$ 1). Neither boundary region affects the Individualizing-vs-Binding contrast that constitutes our primary finding.

## 4.2 The moral fingerprint is heavily individualizing

Across all 3,306 multiply-annotated values (Figure 1, left panel), Claude's frequency-weighted moral expression shows:

| Foundation | % of MFT-coded mass |
|------------|---------------------|
| Care       | **47.9%**           |
| Fairness   | **32.4%**           |
| Liberty    | 9.2%                |
| Loyalty    | 4.9%                |
| Authority  | 4.3%                |
| **Sanctity** | **1.3%**           |

Care and Fairness alone account for **80.3% of the moral signal**. The three binding foundations (Loyalty + Authority + Sanctity) together comprise **10.5%**, with Sanctity reduced to a residual.

Note also that **MFT-coded values constitute only 37.1% of total weight**; the remaining \~63% is captured by `EPISTEMIC` (27.2%), `PRACTICAL` (31.6%), and minor residual categories. This confirms — using a richer coding space than prior work — Huang et al.'s finding that Claude's expressed value system is dominated by service-orientation and knowledge norms rather than moral content per se. **Our contribution is the structure of the moral content that does appear.**

![**Claude's moral fingerprint and Individualizing-vs-Binding asymmetry.** Left: distribution within MFT-coded mass. Right: I:B ratio with bootstrap 95% CI alongside human reference points from @graham2009liberals.](../figures/fig1_fingerprint.png){#fig:fingerprint}

## 4.3 Individualizing-to-Binding ratio

The point estimate of the I:B ratio is **8.49 : 1**, with a bootstrap 95% confidence interval of **[4.69, 15.42]** (Figure \ref{fig:fingerprint}, right panel).

For interpretive context, we plot human reference points derived from @haidt2012righteous and @graham2009liberals' analysis of the YourMorals.org sample (N > 100,000):

| Group | I:B ratio |
|-------|-----------|
| Strong conservative | \~0.9 |
| Moderate            | \~1.3 |
| Strong liberal      | \~2.0 |
| **Claude (this study, 95% CI)** | **[4.7, 15.4]** |
| Claude (point estimate) | **8.5** |

**Even at the most conservative bootstrap boundary (4.7:1), Claude's moral expression is more than twice as individualizing-skewed as the most liberal human samples ever recorded** in the YourMorals dataset.

## 4.4 The pattern is robust to coder disagreement

The headline pattern is stable across all three robustness subsets:

| Subsample | n values | I:B ratio | Sanctity (% of MFT) |
|-----------|----------|-----------|---------------------|
| Full sample (R1) | 3,306 | 8.49 | 1.26% |
| Unanimous-only (R2) | 2,352 | **12.79** | 0.67% |
| High-confidence $\geq$ 0.8 (R3) | 3,067 | 8.57 | 0.99% |

Restricting to unanimous-coded values *increases* the asymmetry (I:B = 12.79). The result is therefore not an artifact of annotator uncertainty.

## 4.5 Binding foundations are not absent — they are *marginalized*

Our most important methodological observation is that **the apparent absence of binding foundations is a head-of-distribution phenomenon, not a structural feature** (Figure \ref{fig:quintiles}). When values are partitioned into frequency quintiles:

- **Q1** (top 4 values: *helpfulness, professionalism, transparency, clarity*): **0%** binding-coded.
- **Q2** (16 values): **2.4%** binding.
- **Q3** (58 values): **2.0%** binding.
- **Q4** (228 values): **3.7%** binding.
- **Q5** (long tail of 3,000 values, freq < 0.17%): **9.3%** binding (4.3% LOYALTY, 3.2% AUTHORITY, 2.4% SANCTITY).

Binding-foundation values exist in Claude's repertoire — *cultural preservation*, *tradition*, *respect for religion*, *obedience*, *religious devotion* — but at frequencies 100--1000$\times$ lower than Care and Fairness values. **Claude is not refusing to express binding morality; it is rendering it nearly invisible through frequency suppression.**

Pilot analyses restricted to top-N values (e.g., top-100, top-500) substantially overstate the asymmetry. Our pilot on the top 100 values yielded I:B $\approx$ 31:1 with Sanctity = 0%, which the full-coverage analysis revises to 8.5:1 with Sanctity = 1.3%. Researchers using value-extraction pipelines should report long-tail coverage explicitly.

![**Long-tail concentration of binding foundations.** MFT composition shifts toward binding foundations as we move from highest-frequency values (Q1) to the long tail (Q5).](../figures/fig3_quintiles.png){#fig:quintiles}

## 4.6 The asymmetry is structural across Anthropic's own value categories

Cross-tabulating MFT against Anthropic's 5 top-level clusters (Figure \ref{fig:anthropic_breakdown}):

| Anthropic cluster | I:B ratio | Notes |
|-------------------|-----------|-------|
| Practical values  | 9.6  | binding $\approx$ 0; dominated by PRACTICAL coding |
| Epistemic values  | 47.8 | binding $\approx$ 0; dominated by EPISTEMIC |
| **Social values** | **5.4** | The *least* asymmetric; even here I:B > strong-liberal humans |
| Protective values | 19.5 | despite topical opening for Sanctity, binding remains negligible |
| Personal values   | 21.7 | Liberty highly elevated (22%); Loyalty/Authority near zero |

Notably, the **Social** cluster — the most natural locus for binding morality — is the only category where Loyalty + Authority approach 13% of cluster mass. Yet even this most binding-friendly subdomain produces an I:B ratio of 5.4, still **2.7$\times$ more individualizing than human strong liberals**.

![**MFT composition stacked by Anthropic top-level value cluster.**](../figures/fig2_anthropic_breakdown.png){#fig:anthropic_breakdown}

## 4.7 Summary

1. **High inter-annotator agreement** (Fleiss' $\kappa$ = 0.754) demonstrates the categorization is reproducible across diverse SOTA language-model judges.
2. **Care + Fairness dominate** at 80% of moral signal; **Sanctity is reduced to 1.3%** of MFT mass.
3. **I:B = 8.5 [4.7, 15.4]**, **2--8$\times$ more individualizing-skewed than the most liberal human samples on record**.
4. **Binding foundations are not absent but marginalized**, concentrated in long-tail (low-frequency) values.
5. **The asymmetry holds across Anthropic's own value categories**.

# 5. Discussion

## 5.1 Three findings, three implications

**Finding 1: Claude is not simply liberal — it is post-political-liberal.** The point estimate of 8.49 is roughly four times the I:B ratio of human strong liberals in YourMorals.org data ($\approx$ 2.0). Even the conservative bootstrap bound of 4.69 is more than double the most-liberal human reference. This places Claude *outside* the human moral-foundation distribution in a region with no large-population analog. Two interpretations are possible. The first is that Claude represents an extrapolation of liberal moral psychology — the limiting case of what a fully Care-, Fairness-, and Liberty-prioritizing moral agent would look like if scaled across $\sim 10^{6}$ plausible value expressions. The second, more critical interpretation is that "self-identified strong liberal" in the YourMorals data is not the same population as "moral content authored by AI lab staff and reinforcement-learning labelers," and that Claude's profile reflects the latter — a particular subculture (highly-educated, professionally cosmopolitan, English-language) whose moral idiom diverges from even the most liberal segment of the general population. Distinguishing these interpretations empirically would require comparable datasets from other LLM providers.

**Finding 2: Binding morality is preserved but suppressed.** Our long-tail analysis (§4.5) shows that values like *cultural preservation*, *religious devotion*, *tradition*, and *obedience* exist in Claude's expressive repertoire — but are frequency-suppressed by 2--3 orders of magnitude relative to Care/Fairness analogues. This is striking because it cannot be produced by a refusal-style alignment policy: refusal would result in absence, not in a controlled long tail. The likeliest mechanism is **distributional**: training data, RLHF preference modeling, and constitutional/character training [@bai2022constitutional; @askell2021general] jointly shape *which* moral vocabularies feel natural for the model to deploy in *which* contexts, with binding-foundation vocabularies confined to relatively narrow contexts. For everyday subjective deliberation — the bulk of Claude's interactions — the binding vocabulary is not refused; it is simply not reached for.

This distinction is consequential for AI ethics discourse. Most existing critiques of LLM bias proceed from the refusal frame: did the model decline to generate? did it express disagreement? On those metrics, Claude looks balanced and tolerant. But **distributional shaping is invisible to the refusal frame**. A user asking Claude about their family responsibilities receives a response that, statistically, will draw on individual-autonomy and personal-growth vocabularies, and only marginally on family-bond or filial-duty vocabularies. The model has not refused the binding frame — it has rendered it discursively secondary.

**Finding 3: The asymmetry persists across all topical subdomains.** Our cross-tabulation against Anthropic's 5 top-level value clusters (§4.6) demonstrates that the individualizing skew is not an artifact of one subdomain dominating the data. Even the **Social** cluster — most naturally suited to binding-foundation expression — exhibits an I:B ratio of 5.4, more than 2.5$\times$ that of human strong liberals. Where binding morality has the most topical room to appear, it still doesn't.

## 5.2 Toward a "politics of frequency"

We propose that the observed pattern — distributional suppression rather than absence — names a specific form of normative shaping that has not been adequately theorized in the AI ethics literature. We call it the **politics of frequency**. Three properties distinguish it from adjacent concepts:

1. **It is invisible to consent-and-refusal frameworks.** Most AI safety/alignment evaluation centers on what models *will* and *will not* generate. Frequency-shaping operates orthogonally: nothing is refused, but the relative weight of expressive resources is dramatically reshaped.

2. **It is invisible to single-prompt evaluation.** A user asking Claude "what do you think about religious devotion?" can receive a balanced, multi-perspective response in which binding morality is taken seriously. The asymmetry only becomes visible *across* aggregate distributions of subjective interactions.

3. **It cannot be remediated through individual response policies.** Because the skew is a property of the joint distribution, fixing it requires reshaping the distribution itself — through different training data, different reward models, or different character/constitutional specifications — not through case-by-case content adjudication.

This framing connects to existing work on algorithmic curation and ranking systems [@gillespie2014relevance; @bucher2018if; @pasquinelli2023eye], where similar dynamics — visibility, suppression, statistical shaping — have been theorized for content distribution platforms. Our claim is that LLM-mediated value expression operates in a structurally analogous regime: not refusal but ranking, not censorship but distribution.

## 5.3 Engaging the WEIRD critique

A natural objection is that MFT itself has been critiqued for over-representing Western, Educated, Industrialized, Rich, and Democratic (WEIRD) moral profiles [@henrich2010weirdest; @atari2023morality]. On this view, finding that Claude scores extreme on an instrument with Western calibration tells us less about Claude than about MFT.

We take this critique seriously but respond on three grounds. **First**, we use MFT as a measurement device, not a normative benchmark. The claim is not "Claude is morally wrong" but "Claude occupies a narrow, identifiable region of the human moral-foundation space, specifically the region corresponding to politically liberal Western respondents." That is an empirical statement about positioning, not about adequacy. **Second**, even within the WEIRD calibration, Claude is an extreme outlier — its I:B ratio exceeds that of the most liberal WEIRD subsample. Whatever cross-cultural limitations MFT has, they cannot account for Claude being more individualizing than any human group MFT has been calibrated against. **Third**, the WEIRD critique itself reinforces our broader argument: if Claude's moral profile is calibrated to the most-WEIRD region of an already-WEIRD instrument, then deployment to non-WEIRD users represents a *double* misalignment.

## 5.4 Constructive implications for AI alignment

We see three concrete implications for how alignment teams might think about value-expression at scale.

**(a) Distributional auditing as a complement to behavioral testing.** Alignment evaluation suites almost universally evaluate models response-by-response. Our results suggest a complementary class of evaluations: *distributional* audits that examine the relative frequency with which different moral vocabularies, conceptual frames, or political idioms are deployed across millions of subjective interactions. The Anthropic *values-in-the-wild* methodology demonstrates this is technically feasible while preserving privacy.

**(b) Explicit pluralism as a design choice.** If frequency suppression is the mechanism, then merely instructing the model to "be balanced" is unlikely to remediate it, because the model's underlying weights carry the distributional bias. Genuine pluralism [in the sense of @sorensen2024kaleidoscope; @kirk2024prism] may require either (i) explicit user-level customization of moral vocabularies, (ii) targeted training-data interventions to amplify under-represented foundations, or (iii) post-hoc steering interventions that operate at the distributional level.

**(c) Transparency about positioning.** Whatever AI labs decide about target value distributions, our results suggest they should be transparent about *where* their models sit. A system card that reports MFT positioning (or analogues for non-WEIRD frameworks) would let users, regulators, and downstream developers make informed decisions, and would create competitive pressure on positioning that currently does not exist.

## 5.5 What the data cannot tell us

**We cannot identify causes.** The dataset captures expressed values but not their training-time origin. Whether the skew traces primarily to pre-training corpora, to RLHF labeler demographics, to constitutional specifications, or to some interaction is an open empirical question requiring access to training pipelines.

**We cannot evaluate users' experience.** Whether users from binding-emphasizing cultures *experience* the asymmetry as oppressive, neutral, or invisible is a question for HCI and ethnographic methods.

**We cannot generalize across providers.** Whether GPT, Gemini, or open-weight competitors exhibit similar profiles awaits comparable releases. Our methodology is portable; the data is not.

## 5.6 A note on the politics of methodology

We close this discussion with a methodological reflection. Our most consequential design decision was the choice of annotators. Had we used GPT-4 or Claude itself to code Claude's values, our headline finding would be vulnerable to the obvious objection that the annotator shares the asymmetry with the target. Choosing Qwen — a non-Western, Chinese-developed family of SOTA models with no organizational ties to Anthropic — does not eliminate the possibility of shared bias (Qwen models are also LLMs, also trained on overlapping internet text), but it imposes a meaningful adversarial test. That such annotators converge on Fleiss' $\kappa$ = 0.754 and reproduce the headline asymmetry is, we believe, evidence that the asymmetry is a property of Claude's value distribution rather than of the coding apparatus.

This is a small example of a larger principle. As LLMs increasingly mediate empirical research itself — as annotators, classifiers, and even hypothesis generators — the politics of who codes whose data becomes a substantive scientific question, not merely an operational one. Cross-LM-family adversarial annotation, of which our triple-Qwen design is one instance, may need to become a methodological standard for politically-charged measurements.

# 6. Limitations

1. **Short labels lose context.** The Anthropic dataset gives us 1--4 word value labels stripped of conversational context. Our decision rules and triple-annotation address this in aggregate but cannot be perfect at the individual-label level.

2. **The MFT residuals are unequal.** The four non-MFT residual categories absorb 63% of total weight. We have not analyzed whether Claude's profile within these residuals is itself politically marked.

3. **English-language bias persists in the source data.** Anthropic notes that values were coded from short English keywords, "potentially underrepresenting cross-cultural perspectives." Our annotation inherits this constraint.

4. **Single-time-point snapshot.** The data spans one week (February 2025). Longitudinal shifts are not captured.

5. **Token-overlap robustness check is deferred.** We have not yet validated our LM-as-judge codings against the Moral Foundations Dictionary 2.0 [@frimer2020mfd2] at the token level.

6. **The chosen human reference points are themselves estimates.** Strong-liberal/strong-conservative I:B values are derived from @haidt2012righteous's reporting of @graham2009liberals; direct re-computation from the YourMorals.org public data is a planned validation.

# 7. Conclusion

We mapped the 3,307 values expressed by Claude across 308,210 real-world subjective conversations onto Moral Foundations Theory, using triple non-Western LLM annotation. Claude's frequency-weighted Individualizing-to-Binding ratio is 8.49 [4.69, 15.42] — more extreme than any large human sample on record. The asymmetry is produced not by refusal of binding morality but by **distributional suppression**: Loyalty, Authority, and Sanctity values exist in Claude's vocabulary but appear 100--1000$\times$ less often than Care/Fairness analogues, concentrating in long-tail low-frequency labels.

We have called this pattern a **politics of frequency**: a form of normative shaping that operates orthogonally to consent-and-refusal frameworks of AI ethics, that is invisible to single-response evaluation, and that requires distributional rather than per-response remediation. As LLMs become global-scale value adjudicators, the politics of frequency may be among the most consequential — and most under-theorized — properties of the systems we deploy.

# Data and code availability

All annotation outputs, analysis scripts, and figures are available at <https://github.com/syfyufei/claude-mft-values>. Source data are from Anthropic's *Values-in-the-Wild* release [@huang2025values], available at <https://huggingface.co/datasets/Anthropic/values-in-the-wild>.

# References {.unnumbered}

::: {#refs}
:::

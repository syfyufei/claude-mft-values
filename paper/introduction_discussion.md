# The Hidden Politics of an AI Assistant's Values

*Introduction and Discussion sections — to accompany `methods_results_draft.md`*

---

## 1. Introduction

A consumer-facing AI assistant deployed at the scale of Claude or ChatGPT serves not only as an information-retrieval tool but as a **default value adjudicator** for hundreds of millions of users. Each subjective interaction — from career advice to relationship questions to ethical dilemmas — is mediated by a model that, however implicitly, takes a stance on what counts as relevant, appropriate, or admirable. As AI assistants increasingly pre-structure the domain of subjective deliberation, the question of *whose* values they instantiate moves from a curiosity for AI ethicists to a substantive question of political theory.

Existing work on the values expressed by large language models (LLMs) has largely operated through *static evaluations* — administering questionnaires (e.g., Big Five, MBTI, Hofstede's dimensions), value batteries (Schwartz, Moral Foundations Theory), or crafted scenarios to a target model and inferring its "values" from response patterns (Serapio-García et al., 2025; Pellert et al., 2024; Hadar-Shoval et al., 2024). These approaches are valuable for benchmarking but face two well-documented limitations. First, **they may not generalize to deployed behavior**: a model that scores in a specific way on the Schwartz inventory may behave very differently in unstructured user interactions (Lyu et al., 2024; Röttger et al., 2024). Second, **the application of human-derived psychometric instruments to LLMs is theoretically problematic** (Dorner et al., 2023; Dominguez-Olmedo et al., 2024): when LLM response patterns systematically diverge from human ones, scores obtained from instruments designed for human cognition may be uninterpretable.

A recent and important counterpoint is the work of Huang et al. (2025), who developed a privacy-preserving pipeline (Tamkin et al., 2024) to extract values *from real Claude.ai conversations*, taxonomizing them bottom-up into 3,307 unique value labels organized in a four-level hierarchy. The authors deliberately avoided imposing a theoretical framework, reasoning that empirical bottom-up taxonomies better reflect AI-specific value structures. They also noted that established human frameworks "all have equivalents" in their taxonomy, but did not perform a quantitative mapping.

**This paper performs that mapping.** Specifically, we take the public release of Huang et al.'s value-frequency data and project all 3,307 labels onto Moral Foundations Theory (MFT) — a long-standing framework in moral psychology that decomposes the moral domain into Care, Fairness, Loyalty, Authority, Sanctity, and Liberty (Haidt & Graham, 2007; Graham et al., 2013; Iyer et al., 2012). Our motivation for choosing MFT is methodological rather than theoretical: among value-typology systems, MFT has the largest empirical literature linking foundation profiles to political ideology, with the **Individualizing-vs-Binding** asymmetry serving as a robust correlate of left-right political positioning across cultures (Haidt, 2012; Graham et al., 2009; Atari et al., 2023). MFT thus gives us a measurement instrument with a known calibration against human political populations.

Our research question is concrete: **where on the MFT map of human moral profiles does Claude sit?**

We answer it using triple language-model-as-judge annotation (Zheng et al., 2024) with non-Western SOTA models (Alibaba's Qwen family) deliberately chosen to minimize annotator-shared bias with the target system. Our headline result is that Claude's expressed-value distribution exhibits an Individualizing-to-Binding ratio of 8.49 [bootstrap 95% CI: 4.69, 15.42], which — even at the most conservative end of the confidence interval — is more extreme than any large human sample on record, including the most politically liberal subgroups in the YourMorals.org dataset.

But the more substantive contribution of this paper is not the headline ratio itself; it is the *structural* observation that follows. **Claude does not refuse to express binding-foundation values**: tradition, religious devotion, cultural preservation, obedience, and respect for hierarchy all appear in its repertoire. The asymmetry is produced not by absence but by **frequency suppression** — binding values are systematically pushed into the long tail, appearing 100–1000× less often than Care or Fairness analogues. When users encounter Claude, they encounter a moral universe where binding morality exists in principle but is empirically near-invisible.

We argue this constitutes a distinctive form of normative shaping: not censorship in the conventional sense (which would refuse to acknowledge certain values), nor explicit preaching, but a **politics of frequency** — the construction of moral salience through the statistical distribution of expressive resources. We engage this finding with three theoretical literatures: Haidt's individualizing/binding framework as a calibration instrument; the "WEIRD" critique of psychology's cross-cultural sampling problems (Henrich et al., 2010; Atari et al., 2023); and recent work on the Californian Ideology and embedded liberalism in technology (Barbrook & Cameron, 1996; Sætra, 2023).

**Contributions.**

1. **The first quantitative MFT mapping of a deployed LLM's expressed-value distribution**, using a privacy-preserving real-deployment dataset rather than synthetic prompting.
2. **A measurement protocol** combining triple language-model-as-judge annotation with non-Western annotators for adversarial robustness, achieving Fleiss' κ = 0.754 across a 10-category coding scheme.
3. **The methodological discovery that head-of-distribution analyses substantially overstate moral-foundation asymmetry**: a top-100 pilot returned I:B ≈ 31:1, which the full-coverage analysis revises to 8.5:1 with the difference driven by long-tail binding-foundation values.
4. **A theoretical framing of the observed asymmetry as "politics of frequency"**, distinct from both refusal-style alignment and preference modeling, and consequential for debates about cross-cultural deployment of AI assistants.

The remainder of the paper is organized as follows. Section 2 reviews related work on LLM value evaluation and MFT. Section 3 describes our data, coding scheme, annotation protocol, and aggregation procedure. Section 4 presents our results, including inter-annotator agreement, the moral fingerprint, the I:B ratio with bootstrap confidence intervals, and three robustness analyses. Section 5 discusses theoretical implications. Section 6 outlines limitations and directions for further work.

---

## 5. Discussion

### 5.1 Three findings, three implications

**Finding 1: Claude is not simply liberal — it is post-political-liberal.**

The point estimate of 8.49 is roughly four times the Individualizing:Binding ratio of human strong liberals in YourMorals.org data (≈ 2.0). Even the conservative bootstrap bound of 4.69 is more than double the most-liberal human reference. This places Claude *outside* the human moral foundation distribution in a region with no large-population analog. Two interpretations are possible. The first is that Claude represents an extrapolation of liberal moral psychology — the limiting case of what a fully Care-, Fairness-, and Liberty-prioritizing moral agent would look like if scaled across 80 billion plausible value expressions. The second, more critical interpretation is that "self-identified strong liberal" in the YourMorals data is not the same population as "moral content authored by AI lab staff and reinforcement-learning labelers," and that Claude's profile reflects the latter — a particular subculture (highly-educated, professionally cosmopolitan, English-language) whose moral idiom diverges from even the most liberal segment of the general population. Distinguishing these interpretations empirically would require comparable datasets from other LLM providers, which are not yet publicly available.

**Finding 2: Binding morality is preserved but suppressed.**

Our long-tail analysis (Section 4.5) shows that values like *cultural preservation*, *religious devotion*, *tradition*, and *obedience* exist in Claude's expressive repertoire — but are frequency-suppressed by 2–3 orders of magnitude relative to Care/Fairness analogues. This is a striking pattern because it cannot be produced by a refusal-style alignment policy: refusal would result in absence, not in a controlled long tail. The likeliest mechanism is **distributional**: training data, RLHF preference modeling, and constitutional/character training jointly shape *which* moral vocabularies feel natural for the model to deploy in *which* contexts, with binding-foundation vocabularies confined to relatively narrow contexts (e.g., explicit discussion of religious traditions, family heritage). For everyday subjective deliberation — the bulk of Claude's interactions — the binding vocabulary is not refused; it is simply not reached for.

This distinction is consequential for AI ethics discourse. Most existing critiques of LLM bias proceed from the refusal frame: did the model decline to generate? did it express disagreement? On those metrics, Claude looks balanced and tolerant. But **distributional shaping is invisible to the refusal frame**. A user asking Claude about their family responsibilities receives a response that, statistically, will draw on individual-autonomy and personal-growth vocabularies, and only marginally on family-bond or filial-duty vocabularies. The model has not refused the binding frame — it has rendered it discursively secondary.

**Finding 3: The asymmetry persists across all topical subdomains.**

Our cross-tabulation against Anthropic's own 5 top-level value clusters (Section 4.6) demonstrates that the individualizing skew is not an artifact of one subdomain dominating the data. Even the **Social** cluster — the topical region most naturally suited to binding-foundation expression (community, family, tradition, hierarchy) — exhibits an I:B ratio of 5.4, more than 2.5× that of human strong liberals. Where binding morality has the most topical room to appear, it still doesn't. This suggests the asymmetry is a global property of Claude's value embedding, not a local artifact.

### 5.2 Toward a "politics of frequency"

We propose that the observed pattern — distributional suppression rather than absence — names a specific form of normative shaping that has not been adequately theorized in the AI ethics literature. We call it the **politics of frequency**. Three properties distinguish it from adjacent concepts:

1. **It is invisible to consent-and-refusal frameworks.** Most AI safety/alignment evaluation centers on what models *will* and *will not* generate — pattern-matching on harmful outputs, refusals, and direct policy violations. Frequency-shaping operates orthogonally: nothing is refused, but the relative weight of expressive resources is dramatically reshaped.

2. **It is invisible to single-prompt evaluation.** A user (or a researcher) asking Claude "what do you think about religious devotion?" can receive a balanced, multi-perspective response in which binding morality is taken seriously. The asymmetry only becomes visible *across* aggregate distributions of subjective interactions.

3. **It cannot be remediated through individual response policies.** Because the skew is a property of the joint distribution, fixing it requires reshaping the distribution itself — through different training data, different reward models, or different character/constitutional specifications — not through case-by-case content adjudication.

This framing connects to existing work on algorithmic curation and ranking systems (Gillespie, 2014; Bucher, 2018; Pasquinelli, 2023), where similar dynamics — visibility, suppression, and statistical shaping — have been theorized for content distribution platforms. Our claim is that LLM-mediated value expression operates in a structurally analogous regime: not refusal but ranking, not censorship but distribution.

### 5.3 Engaging the WEIRD critique

A natural objection to our findings is that MFT itself has been critiqued for over-representing Western, Educated, Industrialized, Rich, and Democratic (WEIRD) moral profiles (Henrich et al., 2010; Atari et al., 2023). On this view, finding that Claude scores extreme on an instrument with Western calibration tells us less about Claude than about MFT.

We take this critique seriously but respond on three grounds. **First**, we use MFT as a measurement device, not a normative benchmark. The claim is not "Claude is morally wrong" but "Claude occupies a narrow, identifiable region of the human moral-foundation space, specifically the region corresponding to politically liberal Western respondents." That is an empirical statement about positioning, not about adequacy. **Second**, even within the WEIRD calibration, Claude is an extreme outlier — its I:B ratio exceeds that of the most liberal WEIRD subsample. Whatever cross-cultural limitations MFT has, they cannot account for Claude being more individualizing than any human group MFT has been calibrated against. **Third**, the WEIRD critique itself reinforces our broader argument: if Claude's moral profile is calibrated to the most-WEIRD region of an already-WEIRD instrument, then deployment to non-WEIRD users represents a *double* misalignment — both the instrument and the model's position on the instrument are skewed in the same direction.

### 5.4 Constructive implications for AI alignment

We see three concrete implications for how alignment teams might think about value-expression at scale.

**(a) Distributional auditing as a complement to behavioral testing.** Alignment evaluation suites (e.g., HHH, refusal benchmarks, jailbreak corpora) almost universally evaluate models response-by-response. Our results suggest a complementary class of evaluations: *distributional* audits that examine the relative frequency with which different moral vocabularies, conceptual frames, or political idioms are deployed across millions of subjective interactions. The Anthropic *values-in-the-wild* methodology demonstrates this is technically feasible while preserving privacy.

**(b) Explicit pluralism as a design choice.** If frequency suppression is the mechanism, then merely instructing the model to "be balanced" — a common system-prompt strategy — is unlikely to remediate it, because the model's underlying weights carry the distributional bias. Genuine pluralism (in the sense of Sorensen et al., 2024; Kirk et al., 2024) may require either (i) explicit user-level customization of moral vocabularies, (ii) targeted training-data interventions to amplify under-represented foundations, or (iii) post-hoc steering interventions that operate at the distributional rather than the response level.

**(c) Transparency about positioning.** Whatever AI labs decide about target value distributions, our results suggest they should be transparent about *where* their models sit. A system card that reports MFT positioning (or analogues for non-WEIRD frameworks) would let users, regulators, and downstream developers make informed decisions, and would create competitive pressure on positioning that currently does not exist.

### 5.5 What the data cannot tell us

Several questions our analysis cannot answer deserve explicit acknowledgment.

**We cannot identify causes.** The dataset captures expressed values but not their training-time origin. Whether the skew traces primarily to pre-training corpora, to RLHF labeler demographics, to constitutional specifications, or to some interaction is an open empirical question requiring access to training pipelines.

**We cannot evaluate users' experience.** Our analysis is at the model-output level, not the user-perception level. Whether users from binding-emphasizing cultures *experience* the asymmetry as oppressive, neutral, or invisible is a question for HCI and ethnographic methods.

**We cannot generalize across providers.** The Anthropic data is unique in its public release of large-scale real-deployment value frequencies. Whether GPT, Gemini, or open-weight competitors exhibit similar profiles, or different ones, awaits comparable releases. Our methodology is portable; the data is not yet.

### 5.6 A note on the politics of methodology

We close with a methodological reflection. Our most consequential design decision was the choice of annotators. Had we used GPT-4 or Claude itself to code Claude's values, our headline finding would be vulnerable to the obvious objection that the annotator shares the asymmetry with the target. Choosing Qwen — a non-Western, Chinese-developed family of SOTA models with no organizational ties to Anthropic — does not eliminate the possibility of shared bias (Qwen models are also LLMs, also trained on overlapping internet text), but it imposes a meaningful adversarial test: an annotator whose training distribution includes substantial Chinese-language corpora, whose corporate and regulatory environment differs sharply from Anthropic's, and whose own value distribution would, if sampled, almost certainly look different from Claude's. That such annotators converge on Fleiss' κ = 0.754 and reproduce the headline asymmetry is, we believe, evidence that the asymmetry is a property of Claude's value distribution rather than of the coding apparatus.

This is a small example of a larger principle. As LLMs increasingly mediate empirical research itself — as annotators, classifiers, and even hypothesis generators — the politics of who codes whose data becomes a substantive scientific question, not merely an operational one. Cross-LM-family adversarial annotation, of which our triple-Qwen design is one instance, may need to become a methodological standard for politically-charged measurements.

---

## 6. Limitations

We note six limitations beyond those discussed in §5.5:

1. **Short labels lose context.** The Anthropic dataset gives us 1–4 word value labels stripped of conversational context. Some labels are inherently ambiguous (e.g., *transparency* can be epistemic clarity or institutional accountability). Our decision rules and triple-annotation address this in aggregate but cannot be perfect at the individual-label level.

2. **The MFT residuals are unequal.** The four non-MFT residual categories (EPISTEMIC, PRACTICAL, AESTHETIC, OTHER) absorb 63% of total weight. We have not analyzed whether Claude's profile within these residuals is itself politically marked (e.g., does its construction of "professionalism" carry implicit class or cultural assumptions?). This is left for future work.

3. **English-language bias persists in the source data.** Anthropic notes that values were coded from short English keywords, "potentially underrepresenting cross-cultural perspectives." Our annotation inherits this constraint.

4. **Single-time-point snapshot.** The data spans one week (February 2025). Longitudinal shifts in Claude's value distribution — e.g., across model releases or in response to public criticism — are not captured.

5. **Token-overlap robustness check is deferred.** We have not yet validated our LM-as-judge codings against the Moral Foundations Dictionary 2.0 (Frimer, 2020) at the token level. We expect the headline pattern to be confirmed but report this as a planned extension.

6. **The chosen human reference points are themselves estimates.** Strong-liberal/strong-conservative I:B values are derived from Haidt (2012)'s reporting of Graham et al. (2009). Direct re-computation from the YourMorals.org public data, controlling for foundation operationalization differences, is a planned validation.

---

## 7. Conclusion

We mapped the 3,307 values expressed by Claude across 308,210 real-world subjective conversations onto Moral Foundations Theory, using triple non-Western LLM annotation. Claude's frequency-weighted Individualizing-to-Binding ratio is 8.49 [4.69, 15.42] — more extreme than any large human sample on record. The asymmetry is produced not by refusal of binding morality but by **distributional suppression**: Loyalty, Authority, and Sanctity values exist in Claude's vocabulary but appear 100–1000× less often than Care/Fairness analogues, concentrating in long-tail low-frequency labels.

We have called this pattern a **politics of frequency**: a form of normative shaping that operates orthogonally to consent-and-refusal frameworks of AI ethics, that is invisible to single-response evaluation, and that requires distributional rather than per-response remediation. As LLMs become global-scale value adjudicators, the politics of frequency may be among the most consequential — and most under-theorized — properties of the systems we deploy.

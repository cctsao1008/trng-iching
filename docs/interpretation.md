# Hexagram Interpretation Methodology v0.2

[繁體中文](https://github.com/cctsao1008/trng-iching/blob/main/docs/interpretation.zh-TW.md) · [Research reference index](https://github.com/cctsao1008/trng-iching/blob/main/docs/interpretation-reference.md)

**Research version:** v0.2 (2026-11-29) · **Standalone document:** 2026-11-30

**Source:** [CR-33 research record](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258392971). This document preserves that working framework; editorial links and usage notes are added for portability.

**Status: working research-document revision, not a validated universal divination theory or software version.** Consolidates CR-29A–E and CR-30–32 into a practical reading framework. Personal research; the owner retains interpretation and decision responsibility. No new casting, code/data/README changes, blind testing, or mandatory validation program. The actual blind study remains deferred by owner decision.

> 問天，觀象，思己。
> 觀象，以知萬物；察變，以明其勢；求真，以辨其理；思己，以正其行。

## 1. Research lineage and warrant for revision

Reopened the #10 body and all current comment records, and the original [CR-29A v0.1](https://github.com/cctsao1008/trng-iching/issues/8#issuecomment-7256174723). This synthesis uses the previously documented source and calculation results; it does not re-audit all editions, rerun the numerical analyses, or independently re-fetch the market outcome.

| Study | Contribution to v0.2 | Evidential status |
|---|---|---|
| [CR-29A](https://github.com/cctsao1008/trng-iching/issues/8#issuecomment-7256174723) | Six steps; attributed four transformations | Working proposal |
| [CR-29B-2](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256413134) | 求真 / 求勢 / 求策; distinguish original question from secondary guidance | Two retrospective linked cases, nonblind comparator |
| [CR-29B-3](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256510866) | Independent review and conditional permutation cross-check | Literal 吉/凶 marker result, not semantic or predictive validation; blind design reference only |
| [CR-29C](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256712531), [Claude review](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256763859) | Whole/part, changing/preserved structure; historical counterexamples | Structural and textual comparison |
| [CR-29C-2](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256854046) | Full 考變占 rules, 貞悔 and historical disagreement | Attributed Song system, not ancient universal law |
| [CR-29D](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7257538023) | Five textual roles, scope, function, conditions and tensions | Qualitative source comparison |
| [CR-29E](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7257686551) | Ji Ben, Shang Binghe and multiple-line alternatives | Historical comparison, not efficacy ranking |
| [CR-30](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258011406) | Contextual bridge, relational analogy and referent | Project-local working principle |
| [CR-31](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258152080) | Formation inputs vs time/nature context; method-dependent ideal selection mix | Profile checks and conditional mathematical benchmark |
| [CR-32](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258295563) | Compare original reading and later outcome without hindsight substitution | One reported externally checked public market outcome; one unknown hidden-fact outcome |

The revision is warranted by increased clarity, classical grounding and practical applicability, **not by demonstrated predictive improvement**. All earlier records and caveats remain authoritative for their scope. The prior partial historical census and source-critical gaps in #7/#8 remain open.

## 2. Four principles and six steps

```mermaid
flowchart TD
    Q["問 Question: what is being asked?"] --> O["觀 Observe: what structure was formed?"]
    O --> R["讀 Read: which texts, under which convention?"]
    R --> I["解 Interpret: what do the texts and images suggest?"]
    I --> S["思 Reflect: how does this apply to this situation?"]
    S --> A["行 Act: judgment, choices, conditions"]
    A -. "When real outcome is naturally available" .-> F["應: compare with original reading"]
    F -. "Learn, do not overwrite" .-> Q
    N["Time, nature, actual facts"] --> O
    N --> S
```

應 is an optional feedback activity, not a compulsory seventh casting/reading step. The six steps are an aid to disciplined thought, not a checklist that every short reading must expose.

| Step | Practical operation | Output |
|---|---|---|
| 問 | Preserve original question, purpose, relevant circumstances and horizon. Separate mixed questions. | 求真, 求勢, 求策 (or combination) |
| 觀 | Verify supplied cast, method, primary, moving positions, preserved structure and relating figure. Distinguish recorded time and formation evidence. | Verified structure, or explicit missing/unresolved status |
| 讀 | Name the textual selection convention; identify main oracle text, supplementary texts and actual priority. | Traceable text basis |
| 解 | Explain the symbolic relation, each text's scope/function/conditions, agreement or tension. | Source-grounded reading, alternatives where material |
| 思 | Bridge that relation to actual context; identify candidate referents, known facts and uncertainty. | Conditional contextual judgment |
| 行 | Address the original question directly where possible; distinguish advice, prediction and fact; retain freedom of decision. | Practical guidance and observation criteria where useful |

If no valid hexagram forms, respect 無卦; do not fabricate a figure or treat an unresolved input as an omen without separate grounds. If the question is missing, provide a general reading rather than inventing circumstances. A complete casting record is useful but not a substitute for the original question.

## 3. 觀 — structural reading

| Component | Role | Boundary |
|---|---|---|
| 本卦 | Whole configuration and possible situation framing | Not automatically the literal present |
| 動爻 | Changed locus and candidate textual focus | Not necessarily the sole relevant text or a physical anomaly |
| 不動爻 | Preserved polarity, positions, trigrams and relational context | Same polarity does not preserve textual meaning |
| 之卦 | Reconfigured whole, comparison, conditional direction or contrast | Not automatically an inevitable future |

Structural identity: R = P XOR M, with bottom-first polarities and a movement mask. A valid modern line-state record determines both figures; an ancient named pair does not recover the historical numerical procedure. Zero moves does not guarantee an unchanging world. Six moves gives polarity complement, not a total change of external circumstances.

## 4. 讀 — source selection without monopoly

**Recommended practical starting convention for v0.2:** retain the v0.1 contextual reading: primary whole context, primary moving-line statements (when present), and relating whole context; distinguish main from supplementary text. For K=0 use the primary judgment as main text and relevant images as context; do not invent a moving line. For K=1 use the primary moving-line text as the focal oracle. For K>=2 retain the relevant changed clauses; do not assign arbitrary priority or suppress inconvenient clauses. Compare an attributed alternative when material, particularly Zhu Xi for K>=3 and the special 乾坤 passages. This recommendation is a research convenience, not a proven superior rule. If a reading explicitly adopts 考變占, actually follow its selection and priority rather than claiming to use it while substituting another convention.

| K | Zhu Xi 考變占 (reference convention) |
|---:|---|
| 0 | Primary judgment; inner 貞, outer 悔 |
| 1 | Primary moving-line statement |
| 2 | Both primary moving-line statements; upper primary |
| 3 | Both judgments, primary 貞 / relating 悔; 前十主貞，後十主悔 per diagram |
| 4 | Both relating stable-line statements; lower primary |
| 5 | Unique relating stable-line statement |
| 6 | If primary 乾/坤, 用九/用六; otherwise relating judgment |

Sources and limitations: [CR-29C-2](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256854046), [CR-29E](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7257686551), [易學啟蒙通釋](https://www.shidianguji.com/zh/book/SK0061/chapter/1l9qr24ok8562), [季本《易學四同別錄》](https://www.eee-learning.com/book/4936). Zhu explicitly extrapolates K=2/4; his K=3 diagram priority must not be omitted, and the full diagram has not been audited here. If its ordering is not verified, read both and disclose that priority is unresolved; do not invent it. Ji Ben emphasizes primary changing 九六 and relating whole image/judgment, disputes stable-line selection and fixed priorities. Shang's historical compilation documents diverse practices rather than a single algorithm. Do not retroactively select the tradition that best fits a known result. No exhaustive six-change consultation census.

```mermaid
flowchart LR
    A["Actual structure and question"] --> B["Declare reading convention"]
    B --> C["Main oracle text"]
    B --> D["Supplementary texts"]
    B -. "Material disagreement" .-> E["Attributed alternative"]
    C --> F["Interpret scope and conditions"]
    D --> F
    E --> F
```

## 5. 解 — textual layers and symbolic transformation

| Text | Main function |
|---|---|
| 卦辭 | Whole judgment and conditions |
| 爻辭 | Particular locus and situation |
| 彖傳 | Explanation of whole meaning, structure or judgment |
| 大象 | Natural image and ethical/practical significance |
| 小象 | Explanation or qualification of a particular line |
| 用九 / 用六, 文言 etc. | Special or additional textual context where warranted |

First understand each passage, then compare. Distinguish shared imagery, complementary function, different scope/stage, conditions/referent, and genuine tension. A favorable whole judgment does not erase a local warning; an adverse situation can coexist with constructive guidance. Wang Bi/Kong Yingda's cross-reading and Wang Fuzhi's caution against forcing harmony both inform this practice. The five studied categories do not exhaust the received Yi tradition.

The four transformations are attributed to the author of 《大象傳之成書、體例與思想研究》, project source ntu-102-1.pdf, particularly ch.4 and ch.5 (source excerpts and attribution in CR-29A/D/30). They concern Greater Image interpretation, not a validated universal inference law.

```mermaid
flowchart TD
    A["卦畫"] --> B["圖象"]
    B --> C["感受 / 大象前句"]
    C --> D["卦名及人文義理"]
    D --> E["啟示 / 大象後句"]
    E --> F["Contextual bridge 情境橋接"]
    Q["Original question, facts, candidate referents"] --> F
    F --> G["Relevant conditional interpretation"]
```

The contextual bridge is a separate project proposal, not an extra step attributed to the thesis. An isolated image is insufficient: wind/thunder in 恆 and 益 supports different readings, and wind's reach in 小畜/觀 illustrates a relational rather than dictionary mapping. Preserve the relation, state why it applies, identify the referent and conditions, acknowledge alternatives. Do not force a literal natural observation from the image.

## 6. 思 — 天、地、人 without conflating kinds of evidence

```mermaid
flowchart TD
    A["Formation: quantum / natural / economic inputs"] --> H["Hexagram"]
    T["Time: calendar and astronomy"] --> C["Relevant background"]
    O["Recorded observation or model"] --> C
    H --> R["Classical texts and attributed interpretations"]
    R --> I["Contextual reflection"]
    C --> I
    Q["Questioner's actual facts, knowledge and experience"] --> I
    I --> J["Bounded judgment and choice"]
```

Quantum, Heaven and Earth, and Myriad Phenomena remain unchanged. Time and astronomical metadata may be informative context without affecting formation; physical/market inputs can also form lines under the existing methods. Do not count an input twice as independent confirmation. R-Trend sign reversal is not necessarily a physical anomaly; measured and modelled quantities differ; classical correspondence is not an established physical mechanism. Cite the specific tradition when using 五行, 干支, seasons or other symbolic systems. Otherwise retain the context without forcing a verdict.

CR-31's ideal benchmark makes K=4/5 selection of relating stable lines under Zhu Xi approximately 3.74%, 51.03%, 59.26% for Quantum, Heaven and Earth, Myriad Phenomena respectively. These are conditional mathematical probabilities, not live frequencies; they make the choice of reading convention consequential, not a basis to prefer a casting method.

## 7. 行 and optional 應 — answer the actual question

| Purpose | Reading output | What counts as later evidence |
|---|---|---|
| 求真 | Plausible possibilities; distinguish alternatives when justified; acknowledge unresolved facts | Independently confirmed fact and a prior discriminating claim |
| 求勢 | Conditional direction, scenario and horizon if supportable; do not invent precision | Defined later outcome compared to original statement |
| 求策 | Practical choices, conditions, risks and responsibilities | Actual decision and consequences, if known |

In consequential matters, combine reading with independently available evidence and risk controls. Reflection can change a decision and the subsequent situation; this is distinct from predicting an independent event. Do not use a symbolic reading alone to identify a culprit, diagnose illness or generate a trading instruction.

When outcomes naturally become known, optionally classify the original claim as consistent, inconsistent, partial, ambiguous or unknown. Distinguish agreement from proof of oracle-specific information. Do not alter earlier wording to fit an outcome, count correlated propositions as independent trials, or infer efficacy from selected historical narratives. No new archive, scheduled study or mandatory blind testing.

## 8. Practical application / 實際使用範本

**Short reading (default):**

1. **卦象與核心判斷** — answer the question's main point; state the actual figure, changed lines, and the limits of the answer.
2. **經文與象義** — cite the chosen oracle and relevant images; explain their relationship.
3. **情境解讀** — connect to actual circumstances; identify important alternative referents or interpretations.
4. **啟示與應對** — explain actionable reflection, conditions, and what remains uncertain.

For a detailed reading, use the full six steps; include time/nature where materially relevant, not merely because metadata exists. Use a compact note rather than a research report for ordinary divination. No obligatory numerical scores or extra casts.

**Worked example, existing 晉九四→剝 (not a new forecast):** primary selected 九四「晉如鼫鼠，貞厲」; 小象「位不當也」; 晉/剝 whole images supplementary. Advancement can coexist with a mismatch of position or conditions. Possible referents include the situation or the decision-maker. Ask which actual conditions support advancement and whether the foundation is adequate. For the existing mixed market question, distinguish direction from exposure/decision guidance; CR-32 documents the earlier mixed-information forecast's directional consistency, but cannot separate oracle contribution from ordinary analysis. No specific trade derived from the symbol.

**Worked example, existing 蒙九二、上九→坤:** original question not recovered, so general interpretive comparison only. Both 包蒙 and 擊蒙 (bounded by 不利為寇，利禦寇) can contribute complementary reception and correction. Zhu's upper-priority convention and the contextual reading differ in emphasis; no claim one is superior or that this is a specific person's situation.

**Worked example, 穆姜:** the recorded 隨 judgment is interpreted through the conditions of her own conduct, not accepted as unconditional auspiciousness. Zhu's later five-change stable-line selection differs. The narrative reports her death in 東宮; source-level consistency is not independent pre-event verification. This example illustrates condition-checking and selection disagreement, not a moral theory of adverse outcomes.

## 9. Chinese practical synopsis / 中文實用摘要

| 階段 | 實際解卦要點 |
|---|---|
| 問 | 原始占問、求真／求勢／求策，確認背景與所問時間。 |
| 觀 | 本卦、動爻、不動爻、之卦；察其整體及局部關係，無卦則無卦。 |
| 讀 | 交代取辭依據；主要占辭與輔助經傳分開，保留不同古典方法。 |
| 解 | 觀象取義，區分卦爻辭、彖、大象、小象的作用及條件，不強行附會。 |
| 思 | 將象義關係與真實情境連結，辨識所指對象、檢查條件及其他可能；適當參照天地曆象。 |
| 行 | 回答原始占問，提出判斷、應對及限制；保留問卦者的選擇。 |

應驗與事後觀察屬自然回饋：保留原始解讀，當結果可知時再比較，不事後改寫，不強求每次都有答案。

**原則：以經為據，以象為引，以事為境，以思為本。** 此為本專案的現代研究摘要，不是《周易》原文。

## 10. Evidence and completion

- Established within scope: structural identities and corpus field comparisons; existence of multiple historical textual conventions; conditional mathematical selection differences.
- Source-supported but contestable: particular classical commentators' interpretations, thesis's four transformations, historical 天人 correspondence.
- Working proposals: six-step v0.2, contextual bridge, suggested default selection and minimal outcome labels. Their practical superiority remains unverified.
- Open: unique referent attribution, empirical divinatory information/efficacy, real observation distributions, celestial-human mechanisms, historical casting reconstruction and edition/census gaps. No assumption either for or against metaphysical possibility.

Retain the seven #10 evaluation criteria as optional review aids, not mandatory scores. CR-33 completes the currently scoped interpretation research roadmap. v0.2 is a working reference for actual use and future naturally arising questions; do not manufacture further milestones. #10 remains open as the research and interpretation record; #7/#8 remain references with documented gaps. No automatic interpretation engine, source acquisition, new cast, code or data change. Diagrams are explanatory schematics.

## 11. Using this document with an AI reader

Provide the original question, the actual casting JSON or Human View (including the method and line values when available), this document, and access to the relevant sources in the [reference index](https://github.com/cctsao1008/trng-iching/blob/main/docs/interpretation-reference.md). Do not create an additional cast merely to interpret an existing one. Use the original record's decoder and profile, not the latest profile by assumption. If the result is unresolved, respect it. If a source cannot be accessed, state that limit instead of implying it was read.

Suggested prompt:

> Interpret the supplied cast and original question using Hexagram Interpretation Methodology v0.2. Consult the relevant classical texts and accessible research references. State the selection convention, distinguish textual evidence from contextual inference, and answer the original question with the four-part reading format. Preserve uncertainty and do not invent missing facts.

The methodology can be supplied as a UTF-8 Markdown file to another AI. A URL or index alone is not the source content: retrieve or supply the referenced material when relevant. No AI integration or automatic storage is required. The AI offers an interpretation; the reader makes the decision.

## 12. Independent-review note — not a new rule

[Claude's 2026-11-30 review](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258900587) accepts the structure and conditional probabilities, but identifies residual selection ambiguity for multiple changes. For K=3, Ji Ben's explanation divides the 20 masks into 10 including the initial line (主貞) and 10 excluding it (主悔). This is operational **as Ji Ben's explanation**; the original Zhu diagram order remains unaudited. The reviewer also proposes fixing the convention before reading and retaining all changed statements with both judgments, with no arbitrary priority. This is a proposed refinement, not a newly adopted mandatory rule. The review notes K=4/5 occurs in roughly 51% and 59% of ideal Heaven and Earth and Myriad Phenomena casts; the alternative conventions may materially differ in those cases. Do not confuse ideal probabilities with observed frequencies or use the review as evidence of efficacy.

For this standalone edition, the CR-33 default remains unchanged. Explain material differences between conventions and preserve selected clauses, including qualifications. Future changes to the default require an explicit research decision.

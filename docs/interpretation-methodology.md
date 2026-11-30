# Hexagram Interpretation Methodology

[繁體中文](https://github.com/cctsao1008/trng-iching/blob/main/docs/interpretation-methodology.zh-TW.md) · [Research reference index](https://github.com/cctsao1008/trng-iching/blob/main/docs/interpretation-reference.md)

[Practical interpretation guide](interpretation-guide.md)

**Version:** v0.2.5 · **Revision discussion:** [#11](https://github.com/cctsao1008/trng-iching/issues/11) · **Original framework:** v0.2 (2026-11-29)

**Source:** [CR-33 research record](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258392971). The working framework is refined through [published-document review](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7268090739) and the [v0.2.2 review](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7268572726). See #11 for decisions and revision history. The original v0.2 remains available at its [pinned revision](https://github.com/cctsao1008/trng-iching/blob/715d62180af5283d9f4af23301ff572a3d9675f4/docs/interpretation.md).

**Status: working research-document revision, not a validated universal divination theory or software version.** Consolidates CR-29A–E and CR-30–32 into a practical reading framework. Personal research; the owner retains interpretation and decision responsibility. No new casting, code/data/README changes, blind testing, or mandatory validation program. The actual blind study remains deferred by owner decision.

> 問天，觀象，思己。
>
> 觀象，以知萬物；察變，以明其勢；求真，以辨其理；思己，以正其行。

> 尊古而不泥古，求新而不妄新。
>
> 有法而不拘法，觀變而不失其本。

Respect antiquity without being bound by it; seek new understanding without inventing it. Use a method without being confined by it; observe change without losing its foundations.

These are project formulations, not quotations from the Zhouyi.

Consider 蒙九二、上九→坤. One passage speaks of 包蒙, the other of 擊蒙. Patient instruction and correction can coexist, but their relationship is not obvious from the casting record alone. A reading needs to move from the structure and texts to the questioner's actual circumstances. The following framework explains that journey; the [guide](interpretation-guide.md) provides a compact procedure for applying it.

## 1. How the framework emerged

The framework grew from classical text comparison, historical readings and the problem of connecting a cast to an actual question. [CR-29A v0.1](https://github.com/cctsao1008/trng-iching/issues/8#issuecomment-7256174723) began with six stages; the following research explains why their boundaries matter. These are the documented foundations, not new validation results.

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

## 2. Four principles and six interpretive activities

The four principles are 觀象、察變、求真、思己. The six activities support a reading, not a required chronological casting ritual. A person may start with a question, a cast, or reflection on a figure. All are legitimate approaches in ordinary use.

| Approach | Starting point | Purpose |
| --- | --- | --- |
| 先問後卜 | Question → cast | Explore an existing question |
| 先卜後問 | Cast → question | Explore a question supplied or formed after casting |
| 觀象而思 | Figure → reflection | Study and reflect without a specific question |

The [繫辭上, as transmitted in 周易正義](https://zh.wikisource.org/zh-hant/周易正義/07.02) says: 「是故君子居則觀其象而玩其辭，動則觀其變而玩其占。」 Its distinction between contemplation and consultation supports observing images and studying their texts in ordinary life, not only when a question arises. Our acceptance of either question/cast order is a contemporary interpretive choice; this passage does not itself prescribe that modern workflow.

The diagram shows relations among activities during interpretation, rather than the chronological order of forming a question and casting.

```mermaid
flowchart TD
    Q["問 Question or reflective purpose"] --> R["讀 Read: which texts, under which convention?"]
    O["觀 Observe: what structure was formed?"] --> R
    R --> I["解 Interpret: what do the texts and images suggest?"]
    I --> S["思 Reflect: how does this apply to this situation?"]
    S --> A["行 Act: judgment, choices, conditions"]
    A -. "When real outcome is naturally available" .-> F["應: compare with original reading"]
    F -. "Learn, do not overwrite" .-> Q
    N["Time, nature, actual facts"] --> O
    N --> S
```

應 is an optional feedback activity, not a compulsory seventh step. The six activities are an aid to disciplined thought, not a checklist that every short reading must expose. 蒙's judgment (初筮告，再三瀆，瀆則不告, in the project corpus) invites reflection on repeatedly consulting merely to obtain a preferred answer. It does not impose a universal one-cast-per-matter rule or require an AI to refuse a reading. Related or distinct questions may be explored with an existing figure when the user intends it; a new cast is also an option, not a prerequisite.

| Step | Practical operation | Output |
|---|---|---|
| 問 | Understand the question or reflective purpose as supplied, relevant circumstances and horizon if applicable. Separate mixed questions. | 求真, 求勢, 求策, or general reflection |
| 觀 | Verify supplied cast, method, primary, moving positions, preserved structure and relating figure. Distinguish recorded time and formation evidence. | Verified structure, or explicit missing/unresolved status |
| 讀 | Name the textual selection convention; identify main oracle text, supplementary texts and actual priority. | Traceable text basis |
| 解 | Explain the symbolic relation, each text's scope/function/conditions, agreement or tension. | Source-grounded reading, alternatives where material |
| 思 | Bridge that relation to actual context; identify candidate referents, known facts and uncertainty. | Conditional contextual judgment |
| 行 | Address the question or reflective purpose directly; distinguish advice, prediction and fact; retain freedom of decision. | Practical guidance and observation criteria where useful |

If no valid hexagram forms, respect 無卦; do not fabricate a figure or treat an unresolved input as an omen without separate grounds. When a user is only providing the guide and figure, acknowledge the available structure and await the question or an explicit request for general meaning. General reflection needs no specific question. Do not invent missing questions or circumstances.

## 3. What changes, and what remains? / 觀

| Component | Role | Boundary |
|---|---|---|
| 本卦 | Whole configuration and possible situation framing | Not automatically the literal present |
| 動爻 | Changed locus and candidate textual focus | Not necessarily the sole relevant text or a physical anomaly |
| 不動爻 | Preserved polarity, positions, trigrams and relational context | Same polarity does not preserve textual meaning |
| 之卦 | Reconfigured whole, comparison, conditional direction or contrast | Not automatically an inevitable future |

Structural identity: R = P XOR M, with bottom-first polarities and a movement mask. A valid modern line-state record determines both figures; an ancient named pair does not recover the historical numerical procedure. Zero moves does not guarantee an unchanging world. Six moves gives polarity complement, not a total change of external circumstances. In interpretation, explain the role or roles assigned to the relating hexagram and the grounds for them. A comparison may also suggest a conditional direction; the role need not be exclusive or fixed before reflection. Do not redefine it retrospectively to fit a known outcome.

## 4. Which texts should we read? / 讀

A reading that takes only a convenient moving statement can lose the relationship among the passages. The contextual approach therefore preserves the whole primary figure, considers the changing loci and compares the relating whole, without treating all passages as equally important. It distinguishes reading the material from deciding its relevance. The [practical guide](interpretation-guide.md#4-read-the-texts-before-weighing-them) owns the current selection table and exceptions.

There is a special reason to distinguish all-change 乾 and 坤: the received text includes 用九 and 用六. [考變占](https://www.shidianguji.com/zh/book/SK0061/chapter/1l9qr24ok8562) assigns them to their respective all-change cases; [左傳昭公二十九年](https://zh.wikisource.org/zh-hant/左傳杜林合注_(四庫全書本)/卷43) associates 乾→坤 with 用九 in Cai Mo's discourse on dragons (not a newly recorded consultation). The project contextual convention therefore treats these special passages as primary and keeps the ordinary lines and whole figures as context. This is an explicitly adopted convention, not a claim that every historical school agrees; [胡煦《周易函書約存》卷七](https://www.shidianguji.com/zh/book/SK0144/chapter/1l9rkgqee1wdg) disputes their status as oracle texts. The guide states the operational distinction.

Historical approaches also differ on what to read when several lines move. Zhu Xi's scheme is a useful attributed comparison, not the exclusive interpretation method:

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

## 5. How do texts and images become meaningful? / 解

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

### Classical vocabulary and structural aids

The [繫辭傳](https://zh.wikisource.org/zh/繫辭傳) connects 吉凶 with gain/loss, 悔吝 with concern or minor faults, and 无咎 with remedying faults. These are starting points for reading the whole clause, not independent scores or guaranteed outcomes.

| Term | Reading aid |
| --- | --- |
| 吉 | Favorable tendency, in the stated context |
| 凶 | Unfavorable tendency or loss, in context |
| 悔 | Regret or cause for concern; examine what can change |
| 吝 | Difficulty or minor fault; examine the qualification |
| 无咎 / 無咎 | No blame; the 繫辭 emphasizes correcting faults |

Read 厲 (danger/caution) and 貞 according to the actual passage and interpretive tradition, not as fixed numerical weights. Preserve conditions such as 貞吉, 利 or 不利; do not turn a favorable clause into an unconditional prediction.

Line relations are optional analytical aids: 中 (positions 2 and 5), 正 (in the conventional parity model, yang in odd positions and yin in even positions), 應 (pairs 1–4, 2–5, 3–6; opposite polarities conventionally correspond), 比 (adjacency), 承 (a lower line supports the higher; especially a yin line below an adjacent yang line, 柔承剛), 乘 (an upper line rides the lower; especially a yin line above an adjacent yang line, 柔乘剛), 卦主 (a line or organizing principle that clarifies the whole figure in a particular tradition). These are relational aids, not automatic favorable/unfavorable verdicts. The broad positional usage and its polarity-specific examples coexist (see [周易傳注卷一](https://zh.wikisource.org/wiki/周易傳注_(四庫全書本)/卷1) and 屯六二's 小象); the polarity condition is essential when invoking 柔承剛 or 柔乘剛. Wang Bi's [明彖](https://zh.wikisource.org/zh-hant/周易略例/明彖), [明爻通變](https://zh.wikisource.org/zh-hant/周易略例/明爻通變) and [辯位](https://zh.wikisource.org/zh-hant/周易略例/辯位) illustrate contextual and relational reading rather than a universal parity score; 辯位 also questions fixed yin/yang assignment at the first and top positions. The earlier CR-29B-3 conditional corpus analysis concerned literal 吉/凶 markers, not interpretation efficacy; it did not establish a further association for 應 or 比 beyond position/polarity in that analysis.

互體 (nuclear trigrams) uses internal sets of three lines, conventionally 2–4 and 3–5. In the 左傳莊二十二 narrative (觀→否), the mountain image has been explained through lines 2–4 of 否 forming 艮. [容齋隨筆](https://ctext.org/wiki.pl?chapter=757111&if=gb) quotes Du Yu's explanation, and [春秋左傳要義](https://ctext.org/wiki.pl?chapter=74892&if=gb) preserves the related commentary. This is an attributed reading supported here by later quotations, not a direct collation of Du Yu's edition or proof that all early consultations used 互體. Use only when helpful and explain the connection.

## 6. How do Heaven, Earth and humanity enter the reading? / 思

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

Quantum, Heaven and Earth, and Myriad Phenomena remain unchanged. Time and astronomical metadata may be informative context without affecting formation; physical/market inputs can also form lines under the existing methods. Do not count an input twice as independent confirmation. R-Trend sign reversal is not necessarily a physical anomaly; measured and modelled quantities differ; classical correspondence is not an established physical mechanism. Cite the specific tradition when using 五行, 干支, seasons or other symbolic systems. Otherwise retain the context without forcing a verdict. DOMAIN labels identify formation sources; Heaven and Earth's phase labels also express the design's symbolic arrangement. Neither automatically determines the meaning of a moving line. Explore physical-domain and phase associations if useful, explaining the basis and distinguishing observed/modelled facts, attributed tradition and project hypothesis. Such associations are not established omen mappings. Heaven and Earth's fixed phase labels belong to the project's formation design, not the traditional 納甲 assignment of stems and branches to trigrams and lines (see [易學象數論・納甲](https://zh.wikisource.org/zh-hant/易學象數論_(四庫全書本)/全覽)). Treat a 納甲/六親 reading as a separate attributed system; comparing it with the project design does not make their assignments interchangeable.

CR-31's ideal benchmark makes K=4/5 selection of relating stable lines under Zhu Xi approximately 3.74%, 51.03%, 59.26% for Quantum, Heaven and Earth, Myriad Phenomena respectively. These are conditional mathematical probabilities, not live frequencies; they make the choice of reading convention consequential, not a basis to prefer a casting method. Under the same ideal models, P(K≥2) is about 46.6%, 96.5%, 98.2%; P(K=6) about 0.024%, 3.29%, 8.78%. This is why the special 乾坤 passages and the different approaches to other all-change figures deserve explicit treatment in the guide. These probabilities are not a reason to recast or prefer a method.

## 7. What does the reading mean for the original question? / 行、應

When a specific question is asked, a reading that explains the text but leaves that question unanswered has missed its purpose. General reflection can instead explore the figure and texts without inventing a question. 求真 seeks understanding of facts or distinguishable possibilities; 求勢 considers direction and conditions; 求策 concerns choices and consequences. These purposes call for different kinds of judgment and evidence. The [guide](interpretation-guide.md) specifies the practical answer and optional observation criteria. Clarity means a substantive judgment with reasons, not certainty or a universal favorable/unfavorable label.

In consequential matters, combine reading with independently available evidence and risk controls. Reflection can change a decision and the subsequent situation; this is distinct from predicting an independent event. Do not use a symbolic reading alone to identify a culprit, diagnose illness or generate a trading instruction.

When outcomes naturally become known, optionally classify the original claim as consistent, inconsistent, partial, ambiguous or unknown. Distinguish agreement from proof of oracle-specific information. Do not alter earlier wording to fit an outcome, count correlated propositions as independent trials, or infer efficacy from selected historical narratives. No new archive, scheduled study or mandatory blind testing.

## 8. What do earlier cases teach us?

These existing research examples illuminate interpretive relationships and limits. For a complete ordinary reading with the four-part output, see the [practical guide](interpretation-guide.md).

**Worked example, existing 晉九四→剝 (not a new forecast):** primary selected 九四「晉如鼫鼠，貞厲」 (鼫 has the annotated variant 碩); 小象「位不當也」; 晉/剝 whole images supplementary. Advancement can coexist with a mismatch of position or conditions. Possible referents include the situation or the decision-maker. Ask which actual conditions support advancement and whether the foundation is adequate. For the existing mixed market question, distinguish direction from exposure/decision guidance; CR-32 documents the earlier mixed-information forecast's directional consistency, but cannot separate oracle contribution from ordinary analysis. No specific trade derived from the symbol.

**Worked example, existing 蒙九二、上九→坤:** original question not recovered, so general interpretive comparison only. Both 包蒙 and 擊蒙 (bounded by 不利為寇，利禦寇) can contribute complementary reception and correction. Zhu's upper-priority convention and the contextual reading differ in emphasis; no claim one is superior or that this is a specific person's situation.

**Worked example, 穆姜:** the recorded 隨 judgment is interpreted through the conditions of her own conduct, not accepted as unconditional auspiciousness. Zhu's later five-change stable-line selection differs. The narrative reports her death in 東宮; source-level consistency is not independent pre-event verification. This example illustrates condition-checking and selection disagreement, not a moral theory of adverse outcomes.

## 9. A shared principle / 共同原則

**以經為據，以象為引，以事為境，以思為本。** This is the project's modern formulation, not Zhouyi text. The practical steps and format are maintained in the guide; the methodology explains their basis.

## 10. Evidence and completion

- Established within scope: structural identities and corpus field comparisons; existence of multiple historical textual conventions; conditional mathematical selection differences.
- Source-supported but contestable: particular classical commentators' interpretations, thesis's four transformations, historical 天人 correspondence.
- Working proposals: six-step v0.2, contextual bridge, suggested default selection and minimal outcome labels. Their practical superiority remains unverified.
- Open: unique referent attribution, empirical divinatory information/efficacy, real observation distributions, celestial-human mechanisms, historical casting reconstruction and edition/census gaps. No assumption either for or against metaphysical possibility.

For a claim of prospective predictive efficacy, distinguish the actual chronology of question formation, casting, interpretation and outcome; do not treat hindsight or a question chosen after inspecting a figure as independently prespecified evidence. This requirement applies to empirical claims, not to ordinary interpretation, and does not imply that one everyday approach is inferior.

Retain the seven #10 evaluation criteria as optional review aids, not mandatory scores: textual accuracy, structural accuracy, rationale for selection, interpretive coherence and alternatives, applicability, actionable reflection, and later verification. CR-33 completes the currently scoped interpretation research roadmap. v0.2.5 refines the working reference for actual use and future naturally arising questions; do not manufacture further milestones. #10 remains open as the research and interpretation record; #7/#8 remain references with documented gaps. No automatic interpretation engine, source acquisition, new cast, code or data change. Diagrams are explanatory schematics.

## 11. Applying the methodology

Use the [interpretation guide](interpretation-guide.md) for the shared practical workflow, required information, exceptions, reading format and optional AI prompt. The [research index](interpretation-reference.md) supports both documents. The guide operationalizes this methodology in a self-contained, casting-method-agnostic form, without requiring access to this repository or another project document. Its research provenance remains here and in the reference index; the Guide itself does not refer back to them. It still requires accurate hexagram information and reliable classical texts where needed. Human and AI readers need not produce identical interpretations.

## 12. How the methodology continues to evolve

[Claude's 2026-11-30 review](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258900587) accepts the structure and conditional probabilities, but identifies residual selection ambiguity for multiple changes. For K=3, Ji Ben's explanation divides the 20 masks into 10 including the initial line (主貞) and 10 excluding it (主悔). This is operational **as Ji Ben's explanation**; the original Zhu diagram order remains unaudited. The reviewer also proposes fixing the convention before reading and retaining all changed statements with both judgments, with no arbitrary priority. That earlier proposal is retained as history. v0.2.1 adopts complete moving-text consideration under the contextual default and explicit reasons for emphasis, not a fixed convention per casting method or forced equal weighting. The review notes K=4/5 occurs in roughly 51% and 59% of ideal Heaven and Earth and Myriad Phenomena casts; the alternative conventions may materially differ in those cases. Do not confuse ideal probabilities with observed frequencies or use the review as evidence of efficacy.

The [second independent review](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7268090739) and [#11](https://github.com/cctsao1008/trng-iching/issues/11) refine the wording, clarify reading vs weighting, preserve justified relating-figure roles, and add optional classical aids. No new casting or validation was performed. The CR-33 contextual approach remains the foundation. New questions can motivate further revisions; previous versions and disagreements remain traceable.

The [v0.2.2 document review](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7268572726) led to clearer classical relationships, explicit special passages for all-change 乾/坤, separation of the project phase design from 納甲, and clearer ownership of procedure by the guide. See [the approved plan](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7268657173); the [v0.2.1 documents](https://github.com/cctsao1008/trng-iching/tree/9da9ad323df14cbfc3eae98313489c3cdce0bcf7/docs) remain available for comparison.

The [v0.2.3 direction](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7269269495) recognizes multiple ordinary approaches and supports upload-first, question-next use. It clarifies the distinction between interpretive activities and chronological rituals, and between ordinary reflection and prospective research. See the [review](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7268992461) and [prior v0.2.2 documents](https://github.com/cctsao1008/trng-iching/tree/4afe3704e8d0e51d90d4db74f17cfc8f608eec28/docs).

The [v0.2.4 direction](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7269472370) makes the Guide independent of the repository, casting implementation and AI platform. Necessary operational explanations are included directly, while this methodology and the reference index retain the research history. The contextual text-selection rules, three ordinary approaches and multi-turn consultation remain unchanged. See [v0.2.3 documents](https://github.com/cctsao1008/trng-iching/tree/7df4cc7aee08b1997ce2e364653261fbca27c1eb/docs) for the prior edition.

The [standalone Guide review](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7269520432) identifies missing definitions after removing project-document dependencies. v0.2.5, approved by the owner, makes the six interpretive activities, verdict vocabulary and optional structural aids explicit in both guides using the existing definitions in this methodology. Broader positional uses of 承/乘 and the specific 柔承剛/柔乘剛 polarity relationships are retained. No change to text selection, interpretive principles, casting or corpus. The [v0.2.4 documents](https://github.com/cctsao1008/trng-iching/tree/2cb3350a22f906a6c02fc2a2aef33785dab30fdc/docs) remain available.

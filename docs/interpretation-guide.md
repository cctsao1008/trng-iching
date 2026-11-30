# Hexagram Interpretation Guide

[繁體中文](interpretation-guide.zh-TW.md) · [Methodology](interpretation-methodology.md) · [Research reference](interpretation-reference.md)

**Methodology version:** v0.2.2 · [Revision discussion](https://github.com/cctsao1008/trng-iching/issues/11)

This guide helps human and AI readers apply the shared methodology to an existing cast. It is not an independent interpretation system. The methodology explains the reasoning, historical traditions and limits behind these practices.

## 1. Start with the question and the actual record

| Input | How to use it |
| --- | --- |
| Original question | Preserve wording, purpose, context and relevant horizon |
| Casting JSON or Human View | Identify the recorded method, line values, primary figure, moving positions and relating figure |
| Classical sources | Retrieve the current corpus for new readings; preserve original edition for historical reproduction |
| Context | Use relevant actual facts, time, astronomy, natural observations and experience; do not force unused metadata |

If the original question is missing, provide only general meaning. If the record is incomplete, say what is missing. Respect 無卦 or unresolved formation. Do not invent values or cast again merely to interpret an existing record; do not redraw for a preferred result. A genuinely new question or changed circumstances may justify a separate consultation.

## 2. Classify what the question seeks

| Purpose | Expected answer |
| --- | --- |
| 求真 — facts | Distinguishable possibilities where supported; otherwise acknowledge unresolved facts |
| 求勢 — direction | Conditional trend, scenario and supportable horizon; where meaningful, a contrary observation |
| 求策 — decision | Options, conditions, risks, actionable reflection and personal choice |

Separate mixed purposes. Do not replace the actual question with generic advice.

## 3. Observe the structure

Read positions bottom to top. Verify the original decoder/profile; do not apply the latest encoding to an old record. With primary polarity P and moving mask M, the relating polarity is R = P XOR M. Check the recorded figures and changed positions against this identity when line values are available. If no lines move, do not invent a relating figure. A stable polarity does not imply identical meaning; full change is polarity complement, not total change of reality.

## 4. Read the texts before weighing them

Choose and name the textual convention. Under the recommended contextual convention:

| Moving count K | Texts to consider |
| --- | --- |
| 0 | Primary judgment as main text; relevant images as context |
| 1 | Primary moving statement as focus; primary and relating whole context |
| 2–5 | All primary moving statements, including qualifications; primary and relating whole context; justify emphasis later |
| 6, primary 乾 or 坤 | 用九 or 用六 respectively as the main passage; consider all ordinary moving statements and whole figures as context |
| 6, other primary figures | All six primary moving statements and whole-figure context; justify emphasis later |

An explicitly chosen alternative tradition has its own selection and priority, not a hidden substitute. Compare a materially different convention when relevant, especially Zhu Xi for K≥3. The methodology contains the complete seven-case 考變占 table, the unresolved original diagram-order limitation and Ji Ben's attributed three-change explanation. For K=6 with primary 乾/坤, the special passage is primary under our contextual convention as well as Zhu Xi's. For other all-change figures, compare Zhu Xi's relating judgment where materially relevant. The methodology explains the classical basis and historical disagreement. Do not mix conventions without explanation. The contextual default does not assign equal importance to all moving lines or require a long quotation dump in the final answer.

```mermaid
flowchart TD
    A["Verify the cast"] --> B["Name the convention"]
    B --> C["Consider complete selected texts"]
    C --> D["Understand conditions and relations"]
    D --> E["Weigh relevance with reasons"]
    E --> F["Answer the question"]
```

## 5. Interpret and connect

| Component | Application |
| --- | --- |
| Primary figure | Whole context, not necessarily literal present |
| Moving lines | Changed loci; account for all under the contextual default |
| Stable lines | Preserved structure and optional attributed relationships |
| Relating figure | Explain justified role(s): reconfigured whole, comparison, contrast or conditional direction |
| Textual layers | Distinguish 卦辭、爻辭、彖、大象、小象 and special passages |
| Classical aids | Use verdict vocabulary and 中、正、應、比、承、乘、卦主 or 互體 where helpful, with attribution; no scoring |

Understand individual passages before synthesizing. Explain complementary or conflicting meanings, conditions and important alternatives. State why an emphasis or candidate referent applies. Do not omit countervailing material or retrospectively choose a role to fit a known outcome.

## 6. Use nature and real-world information thoughtfully

DOMAIN labels identify formation inputs; Heaven and Earth's phase labels also reflect its symbolic design, not traditional 納甲 assignments. If using 納甲/六親, name it as a separate tradition and distinguish its assignments from the project labels; do not silently combine them. Explore relevant associations with reasons, distinguishing measured/modelled facts, classical interpretations and hypotheses. Neither automatically assigns an omen to a line. Use time and nature only where materially relevant; cite traditions for Five Phases, stems/branches or similar readings. Do not count formation inputs again as independent confirmation. Ideal moving-line probabilities are not live frequencies or evidence of efficacy.

## 7. Answer in four parts

| Part | What to communicate |
| --- | --- |
| 卦象與核心判斷 | Question type where useful, actual primary/moving/relating structure, direct answer and key limitations |
| 經文與象義 | Convention, selected texts, reasons for emphasis and materially different readings |
| 情境解讀 | Actual circumstances, symbolic-to-context bridge, conditions and alternatives |
| 啟示與應對 | Practical reflection, choices, observation criteria where useful and uncertainties |

For a detailed question, expand into 問、觀、讀、解、思、行. A brief header may show question type, P→R, moving positions, convention and main text. No compulsory checklist display, numeric score or predetermined conclusion. Give a substantive answer suited to the original purpose: for 求真, distinguish plausible possibilities or state why the facts remain unresolved; for 求勢, state a favorable, unfavorable, conditional or unclear direction with reasons; for 求策, identify a preferred approach or explain why alternatives remain open. Clarity does not require certainty, and not every question calls for a 吉/凶 verdict. Distinguish fact, forecast and guidance. Do not use symbolism alone to identify a culprit, diagnose illness or issue a trading instruction.

If later outcomes naturally become known, compare them with the original statement: consistent, inconsistent, partially consistent, ambiguous or unknown. Do not rewrite the reading, treat correlated features as independent successes or infer predictive efficacy from selected matches. No scheduled testing is required.

## 8. A complete illustrative reading

This example uses the README's 泰六五→需 figure, with a hypothetical generic question rather than a recorded cast or forecast. No time, domain observations or personal circumstances are assumed.

**Question:** How should I proceed with something I am currently working on?

**Purpose:** 求策, with 求勢 context  
**Figure:** 11 地天泰 → 05 水天需 · K = 1 · 六五 moving  
**Convention:** contextual; Zhu Xi's K = 1 selection also takes 泰六五 as the main text.

### 1. Hexagram and core judgment / 卦象與核心判斷

**Favorable, with conditions.** The symbolic reading favors continuing the effort through constructive cooperation, while allowing time for the necessary conditions to mature rather than forcing immediate progress.

### 2. Classical text and symbolic meaning / 經文與象義

泰 judgment: 「小往大來，吉亨。」  
Main passage, 六五: 「帝乙歸妹，以祉，元吉。」  
需 judgment: 「有孚，光亨。貞吉，利涉大川。」

The marriage image in 泰六五 can suggest a mutually beneficial arrangement; 以祉 ties the favorable judgment to blessing or benefit, rather than promising success irrespective of circumstances. Here 需 is a conditional direction and a contrast to 泰's openness: progress calls for trust, readiness and appropriate timing.

### 3. Contextual interpretation / 情境解讀

If progress depends on cooperation, examine whether expectations, responsibilities and support are aligned. The image does not establish that a particular partner exists or that an agreement will be reached. Without further facts, timing and outcome remain unknown.

### 4. Reflection and response / 啟示與應對

Continue preparation and communication; advance when commitments and required conditions are in place. If cooperation deteriorates or essential resources do not materialize, reconsider the favorable reading and adjust the plan. The advice is a contextual interpretation, not a guaranteed prediction.

## 9. Using the guide with AI

Provide the original question, actual casting record, methodology, guide and relevant references. A URL or index alone is not its content: retrieve relevant sources or disclose lack of access. Preserve the user's language and autonomy.

> Interpret the original question and actual cast using the trng-iching methodology and guide. Consult relevant classical texts and accessible research; use time and natural context only where materially relevant. Verify the structure, name the convention, consider all moving texts under the contextual default and prioritize 用九/用六 for all-change 乾/坤, explain the relating figure's role and any weighting with reasons, and distinguish source text from interpretation and real-world inference. Answer in the four-part format, preserve uncertainty and do not invent missing facts or recast merely to interpret the existing record.

This is an optional prompt for human or AI use, not an automatic integration. See the methodology for the research basis and worked examples.

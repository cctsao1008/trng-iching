# Hexagram Interpretation Guide

[繁體中文](interpretation-guide.zh-TW.md) · [Methodology](interpretation-methodology.md) · [Research reference](interpretation-reference.md)

**Methodology version:** v0.2.1 · [Revision discussion](https://github.com/cctsao1008/trng-iching/issues/11)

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
| 2–6 | All primary moving statements, including qualifications; primary and relating whole context; justify emphasis later |

An explicitly chosen alternative tradition has its own selection and priority, not a hidden substitute. Compare a materially different convention when relevant, especially Zhu Xi for K≥3. The methodology contains the complete seven-case 考變占 table, the unresolved original diagram-order limitation and Ji Ben's attributed three-change explanation. For K=6, compare Zhu's 用九/用六 for primary 乾/坤 or relating judgment otherwise where useful. Do not mix conventions without explanation. The contextual default does not assign equal importance to all moving lines or require a long quotation dump in the final answer.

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

DOMAIN labels identify formation inputs; Heaven and Earth's phase labels also reflect its symbolic design. Explore relevant associations with reasons, distinguishing measured/modelled facts, classical interpretations and hypotheses. Neither automatically assigns an omen to a line. Use time and nature only where materially relevant; cite traditions for Five Phases, stems/branches or similar readings. Do not count formation inputs again as independent confirmation. Ideal moving-line probabilities are not live frequencies or evidence of efficacy.

## 7. Answer in four parts

| Part | What to communicate |
| --- | --- |
| 卦象與核心判斷 | Question type where useful, actual primary/moving/relating structure, direct answer and key limitations |
| 經文與象義 | Convention, selected texts, reasons for emphasis and materially different readings |
| 情境解讀 | Actual circumstances, symbolic-to-context bridge, conditions and alternatives |
| 啟示與應對 | Practical reflection, choices, observation criteria where useful and uncertainties |

For a detailed question, expand into 問、觀、讀、解、思、行. A brief header may show question type, P→R, moving positions, convention and main text. No compulsory checklist display, numeric score or fixed final conclusion. Distinguish fact, forecast and guidance. Do not use symbolism alone to identify a culprit, diagnose illness or issue a trading instruction.

If later outcomes naturally become known, compare them with the original statement: consistent, inconsistent, partially consistent, ambiguous or unknown. Do not rewrite the reading, treat correlated features as independent successes or infer predictive efficacy from selected matches. No scheduled testing is required.

## 8. Using the guide with AI

Provide the original question, actual casting record, methodology, guide and relevant references. A URL or index alone is not its content: retrieve relevant sources or disclose lack of access. Preserve the user's language and autonomy.

> Interpret the original question and actual cast using the trng-iching methodology and guide. Consult relevant classical texts and accessible research; use time and natural context only where materially relevant. Verify the structure, name the convention, consider all moving texts under the contextual default, explain the relating figure's role and any weighting with reasons, and distinguish source text from interpretation and real-world inference. Answer in the four-part format, preserve uncertainty and do not invent missing facts or recast merely to interpret the existing record.

This is an optional prompt for human or AI use, not an automatic integration. See the methodology for the research basis and worked examples.

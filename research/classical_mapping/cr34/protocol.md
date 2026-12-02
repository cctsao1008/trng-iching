# CR-34: structural and symbolic information in the Zhouyi (frozen protocol v1.1)

**Issue:** #23. Design: v1 ([7349238818](https://github.com/cctsao1008/trng-iching/issues/23#issuecomment-7349238818)), ChatGPT review ([7349314399](https://github.com/cctsao1008/trng-iching/issues/23#issuecomment-7349314399)), and v1.1 addendum ([7350218120](https://github.com/cctsao1008/trng-iching/issues/23#issuecomment-7350218120)).

**Owner decision (reported, 2026-12-02, chat).** The owner froze v1.1 and approved execution of:
- the primary analysis;
- X1–X6 and X8–X11, with X7 deferred.

Working files live under `research/classical_mapping/cr34/`, with no change to `data/` or runtime code. Claude and ChatGPT annotate independently, then reconcile and verify.

## Question

Under a frozen source-linked dictionary (說卦 ch. 11, witness-informed scope) and a fixed structural rule (upper ∪ lower trigram), does the received 卦辭/爻辭 concrete imagery fall within the predicted image set more often than under figures shuffled across blocks?

## Pins

| Item | Pin |
| --- | --- |
| Repository | `46eb6cd` |
| `data/zhouyi.json` | blob `7182985d…` |
| `data/shuogua.json` | blob `ec545084…` |
| `iching.py` | blob `90fb5300…` (structure is parsed with `ast`; the module is not executed) |
| Witness | Kanripo `KR1a0001_067.txt` blob `13dbcdae…` at `8284adbf…` |

## Files

| File | Role |
| --- | --- |
| `lexicon.json` | Frozen typed L1, orthography tables, exclusions and extension lexicons |
| `codebook.md` | Frozen annotation rubric and procedure |
| `analyze.py` | `validate`, `diff` (no scoring) and `run` (reconciled input only) |
| `annotations/claude.json`, `annotations/chatgpt.json` | Independent passes |
| `annotations/reconciliation.md`, `annotations/reconciled.json` | Reconciliation decision log and the reconciled annotation |
| `results.json` | Output of `run` |

## Primary analysis (single inferential comparison)

The configuration is L1, R0, M1, presence of a distinct typed lemma per passage, and witness-informed scope.

- **Statistic:** T = matched units / all coded units.
- **Null:** the 64 figures are permuted across the 64 fixed blocks. B = 9,999, seed 20261202, `numpy.random.default_rng` (PCG64), with `rng.permutation(64)` drawn per replicate in order.
- **p-value:** `p = (1 + #(T_perm ≥ T_obs)) / (B + 1)`, one-sided.
- **Decision:** a positive effect and p ≤ 0.05.

**Also reported (descriptive):**
- the null mean and 2.5/97.5 % quantiles, and the difference in percentage points;
- the ceiling `T_max` and the normalized excess (only when its denominator is > 0; no bands);
- the equal-weight block mean;
- leave-one-block-out influence, using the same permutations;
- the judgment and line subsets;
- per-trigram set sizes, per-lemma base rates, per-hexagram counts and unmatched lemmas.

## Exploratory extensions (descriptive; no inferential claims)

| ID | Description |
| --- | --- |
| X1 | R1: adds the nuclear trigrams at lines 2–4 and 3–5 |
| X2 | M0: strict typed surface forms, with their own units and denominator |
| X3 | E-q: eligible qualified entries (黑, 赤, 月, 腹, 鹵) |
| X4 | S-scope: 月 and 赤 treated as unqualified |
| X5 | E-08: animals |
| X6 | E-09: body parts |
| X8 | Occurrence counting |
| X9 | Pair-preserving null, seed `[20261202, 9]` |
| X10 | Units identical to the fixed block's own name removed before permutation |
| X11 | 冑/胄, 鱉/鼈 and 蠃/螺 equivalences |
| X7 | Persons (E-H): **deferred** |

## Interpretation limits

- The result is an association within the received textual system, under the pinned captured transcription and the stated scope convention.
- It does not show general derivability, authorial intent, historical causation, physical mechanism or predictive efficacy.
- Circularity: 說卦 may systematize imagery taken from the 卦爻辭.
- Both annotators are LLMs familiar with the text, so annotation is neither independent nor blind.
- No novelty claim is made before a targeted literature inventory.

## Freeze notes (model choices, recorded per ChatGPT review 7350414803; no rule change)

The following are **analytical conventions of this model, not proven lexical facts**:

- **Sense and colour readings:** 大涂 is read as road, `塗[road]`. 蒼筤 and 玄黃 are each one colour referent. 駁 is treated as a pattern modifier, not a colour. 戈兵 is read in its weapon sense.
- **Witness-informed qualifier scope:** this is a convention adopted for the analysis. It does not reconstruct ancient punctuation.
- **X3 is deliberately restricted** to five eligible qualified entries (黑, 赤, 月, 腹, 鹵). It is not an exhaustive inventory of concrete words inside qualified phrases.
- **Orthography:** exact characters only, apart from 涂≡塗 within the road sense. Known consequence: the target's 轝 does not match 輿. This is reported, not changed.

None of these may be tuned using target matches. Every executed extension is reported, including unfavourable results.

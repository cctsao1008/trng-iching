# CR-34 annotation codebook (frozen, v1.1)

Applies identically to the target corpus and the lexicon. Protocol: issue #23, comments 7349238818 (v1) and 7350218120 (v1.1). The record of owner approval is in #23.

## 1. Target passages

- `data/zhouyi.json` at `46eb6cd`, for blocks `n` = 1–64. Each block has two kinds of passage key:
  - `NNN-J`: the judgment;
  - `NNN-1` to `NNN-6`: the ordinary line texts, numbered bottom to top.
- Total: 448 keys. Every key must be present, even when it holds no units.
- Not annotated: `special_line` (用九/用六), `tuan`, `image`, `line_images`, `wenyan`, hexagram names and line labels.

## 2. Primary categories (concrete, perceivable referents only)

| Code | Category | Includes |
| --- | --- | --- |
| A | animal | Birds, fish, reptiles, insects and the dragon. Also animal parts and products: meat, dried meat, hide, horn, tusk, feather, shell, cowrie. |
| P | plant | Trees, grasses, reeds, roots, shoots, flowers, fruit, gourds. Plant foodstuffs while still produce. |
| B | human body part | Including blood and skin of persons. |
| C | celestial or weather phenomenon | Sky, sun, moon, stars, wind, rain, cloud, thunder, lightning, frost, ice, fire. |
| G | landform, water, ground or road | Mountains, hills, rivers, marshes, sand, mud, pits, fields, wilds, suburbs, shores and roads. |
| R | artifact, vehicle, weapon, built structure or prepared item | Vessels, clothing, tools, fetters, carts and their parts, houses, gates, walls, wells, towns. Prepared food and drink (酒, 食 *as food*). |
| M | material | Metal (金), jade (玉), stone (石, 磐), but only where the word denotes the substance. |
| K | colour | Only where a colour is actually meant in context. |

**Not coded in primary:**
- H: persons, kin, roles, titles, troops, the dead, ghosts. This is extension X7, deferred.
- Proper names of persons, states or peoples.
- Abstract nouns, qualities, states, actions and verbs.
- Time words (晝, 夜, 日 *as day-count* or 已日, 旬, 年, 歲, 月 *as month*).
- Numbers and measures.
- Directions (東, 西, 南, 北 *as directions*).
- Prognostic and formula words (吉, 凶, 悔, 吝, 厲, 无咎, 貞, 亨, 利, 元, 孚, 有攸往 …).
- Hexagram-name words used as verbs or abstract terms.

## 3. Units

**Every unit records:**
- `surface`: the minimal noun phrase as written, including modifiers;
- `cat`;
- `lemma`: the head object noun, either a string or a list of strings for a split binome;
- optional `mods`: `{"K": colour}` and/or `{"M": material}`;
- `n`: the number of occurrences in the passage;
- optional `fig`: true if the use is figurative;
- optional `note`.

**Head rule.** Strip modifiers of size, age, sex, number, quality, ownership, place-name and pattern; the object noun remains.

| Surface | Lemma |
| --- | --- |
| 牝馬 | 馬 |
| 靈龜 | 龜 |
| 大車 | 車 |
| 岐山 | 山 |
| 枯楊 | 楊 |
| 碩果 | 果 |

**Colour and material modifiers.**
- A colour modifier becomes a separate K unit, recorded in `mods.K`. For example, 黃牛 gives the unit (A, 牛) with `mods.K` = 黃.
- A material modifier that denotes the object's substance becomes an M unit, recorded in `mods.M`. For example, 金矢 gives (R, 矢) with `mods.M` = 金.
- A standalone colour or material word is coded as a unit in its own right.

**Coordinate binomes.**
- A binome naming two distinct objects is split, with `lemma` as a list. Only the components are counted; the whole string is never counted as an additional unit.
- A binome naming one referent stays whole. This is a frozen list: 玄黃 (K), 蒼筤 (K).
- Disyllabic names of one species or object stay whole: 葛藟, 蒺藜, 莧陸, 鴻 and similar.

**Sense tags (frozen).** The lemma must carry a sense tag in these cases:

| Lemma | Sense tag(s) |
| --- | --- |
| 塗 | `塗[road]` or `塗[mud]` |
| 兵 | `兵[weapon]` (R); the troops sense is H and is not coded |
| 坎 | `坎[pit]` (G) |
| 震 | `震[thunder]` (C), only where a thunderclap or quake is meant |

Other homographs are distinguished by category alone:
- 耳: B for a person's ear, R for a vessel's handle-ear.
- 金: M for the substance; not coded where it figuratively describes a person.

**Counting.**
- Presence: distinct `(cat, lemma)` per passage, counting K and M modifier units as separate units.
- Occurrence counting (X8) uses `n`.

## 4. Procedure

**Two independent passes.**
- Claude: `annotations/claude.json`.
- ChatGPT: `annotations/chatgpt.json`.
- Annotate from the text alone. Hide hexagram numbers, names and structure where practicable, for example by working in a shuffled order.
- Do **not** consult the lexicon match status or any score while annotating.

**Commitment.** The first finished pass is committed by publishing its SHA-256 in #23. The file itself is added after the other pass is committed.

**Reconciliation.**
- Every disagreement is listed with `analyze.py diff`, which computes no scores.
- Each disagreement is resolved by applying this codebook.
- Each decision is logged in `annotations/reconciliation.md`.
- The result is `annotations/reconciled.json`.

No matching or scoring happens before the reconciled file is committed.

**Limitation.** Both annotators are LLMs familiar with the text. They are neither independent nor blind.

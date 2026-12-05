# Reference data provenance and licensing

## Zhouyi

`zhouyi.json` is an extracted and structured transcription of the received
Zhouyi text from [Chinese Wikisource](https://zh.wikisource.org/wiki/周易).
The ancient work is public domain. Applicable modern editorial contributions
and this adapted transcription are distributed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Attribution: Chinese Wikisource contributors; see each pinned page URL in
`zhouyi_sources.json` for source and revision history. Changes: extraction from HTML,
separation of headings and passages, outer whitespace trimming, newline
joining, structured JSON arrangement; source characters and punctuation
retained where extracted. No endorsement is implied.

Source policy: https://zh.wikisource.org/wiki/Wikisource:版權信息

Corpus acquisition and captured-source projection audit: 64/64, 966 text units.
2026-11-25 extraction cleanup: removed a repeated Wikisource variant-tooltip CSS block from 32 ordinary line statements. Explicit inline variant annotations in ordinary lines are separated from the base reading; `text_with_variants` preserves the CSS-free annotated source string. Source revision IDs and captured HTML hashes remain unchanged. This is a lossless textual cleanup relative to the captured transcription (excluding CSS), not a fresh retrieval or edition collation.
2026-11-29 whitespace cleanup: removed five stray ASCII spaces that followed full-width punctuation in four passages (13 同人 judgment, 25 無妄 Tuan, 38 睽 上九, 47 困 Tuan). No characters or punctuation changed. Variant-reading annotations (`text_with_variants`, 44 line statements) are unchanged; Human View now displays them beneath the base reading, e.g. 34 大壯 九四 base 「壯于大轝之腹」 with notes 一作「輿」, 一作「輹」.
2026-11-30 editorial punctuation correction: 23 剝 judgment 「不利。有攸往。」 → 「不利有攸往。」. The captured transcription split one clause with a full stop, reversing its sense; the same page's Tuan quotes it as one clause (「不利有攸往，小人長也」), as do the received Wang Bi and Zhu Xi readings. One full stop removed; this is the only editorial change to source punctuation. A scan of all 64 judgments against their Tuan and all 384 line statements against their Lesser Image found no other full stop splitting a quoted clause.
2026-11-30 collation corrections. The corpus was compared character by character (judgments, line statements, Tuan, Greater and Lesser Image) with Kanseki Repository KR1a0001 (TLS base edition, https://github.com/kanripo/KR1a0001) and a Wang Bi 《周易注》 transcription, with two modern transcriptions as auxiliary witnesses. Corrected:
- 14 simplified-conversion residues, against all witnesses: 坎 六四 Lesser Image 济→際; 解 六三 and 漸 九三 Lesser Image 丑→醜; 漸 九五, 渙 九二, 中孚 九二 Lesser Image 愿→願; 小過 六五 Lesser Image 云→雲; 豐 上六 觌→覿; 隨 六二/六三/上六 Lesser Image 系→係 (the 隨 六二 line already reads 係); 姤 初六 text, variant string and Lesser Image 系→繫.
- 5 unannotated deviations where every witness agrees against the transcription: 蒙 上九 Lesser Image 「利禦寇」→「利用禦寇」; 履 Tuan omit 「利貞」 after 「不咥人，亨」; 大畜 九三 omit 「吉」 after 「利艱貞」; 渙 初六 omit 「悔亡」; 中孚 六三 Lesser Image 「可鼓或罷」→「或鼓或罷」.
The current corpus contains 44 ordinary line statements with explicit 一作 annotations (44 `text_with_variants` fields). The variant notes are retained; the 姤 初六 base reading and its annotated string were corrected from 系 to 繫. Otherwise retained: edition-lineage differences from the Wang Bi text (e.g. 坎 Tuan 坎之時用, 革 Tuan 革而信也, 夬 九二 Lesser Image 莫夜有戎, 剝 Greater Image 山附地上), and editorial readings with known precedent (萃 judgment without initial 亨; 賁 Tuan 剛柔交錯; 履 上九 考詳). The pinned Wikisource revisions were not re-fetched; whether each corrected reading originates in the source page or in extraction is not established.

The original acquisition audit was a captured-source projection audit, not an independent cross-edition collation. The subsequent comparison described above was limited to judgments, ordinary line statements, Tuan, Greater and Lesser Image; it is not a comprehensive critical-edition collation of all corpus fields. The pinned source revisions and captured HTML hashes remain historical provenance, not hashes of the corrected corpus. The historical
acquisition and audit tools remain available in Git history at
`6f09df4a6c5aff6e3537e5e47fe7ec6c02963685`.

## Bianzhan (變占)

`bianzhan.json` encodes 朱熹's changing-line text-selection rules from 《易學啟蒙・考變占》 as selectors and priorities, with each rule sentence quoted as evidence. The work is public domain. Witnesses are Kanseki Repository transcriptions of three independent works quoting 朱熹, all in the 文淵閣四庫全書 base edition: 胡方平《易學啟蒙通釋》 (KR1a0062), 《御纂周易折中》 卷二十 (KR1a0117) and 韓邦奇《啟蒙意見》 (KR1a0094). Pinned commits, file hashes and page locators are in `bianzhan_sources.json`.

The rights status of the Kanseki Repository transcription layer has not been established (recorded as `unknown`). Only the rule structure and the short rule sentences needed as evidence are included; no transcription is reproduced in bulk. Variant readings between witnesses are recorded with each passage. 朱熹's K = 3 priority depends on an unverified diagram order and is recorded as unknown.

## Najia (納甲)

`najia.json` encodes the 京房 eight-palace 納甲 layout as used in 《增刪卜易》 and 《卜筮正宗》: 8 palaces, 64 hexagrams, 384 lines with stem, branch, element and 六親, structural hidden-line candidates, the 16 trigram-half 納甲 rows, six spirits, 旬空, branch clashes and nine scoped rules. Most line values are derived from verified tables and checked against charts; they are not transcribed text. Short quotations are kept only as evidence.

Witnesses (all pre-modern works; the ancient text is public domain):
- 《京氏易傳》 (四部叢刊 and 文淵閣四庫全書), 《欽定協紀辨方書》 and 《六壬大全》 (文淵閣四庫全書): Kanseki Repository transcriptions. Transcription-layer rights not established beyond a collection-level CC BY-SA 4.0 statement reported in review.
- 《增刪卜易》 and 《卜筮正宗》: 殆知閣 digital corpus (https://github.com/garychowcmu/daizhigev20). Underlying editions unidentified, rights unknown.
- 《增刪卜易》 Chinese Wikisource revision 2572918: CC BY-SA 4.0 editorial contributions, cited through an owner capture. Modern additions in that transcription are not used.
- 《增刪卜易》 1925 上海文明書局 print: National Library of China scan hosted on Wikimedia Commons, which tags it public domain (PD-China). Cited for page locators and variant readings on the collated pages only.

Pinned commits, file hashes, locators and notes are in `najia_sources.json`. Only rule structure, derived mappings and short evidence sentences are included; no transcription is reproduced in bulk. The unverified rule (增刪卜易's moving-line interaction scope) and the single-work 六合 pairs are marked as such; trigram-level 回頭克 is verified only for pure-hexagram changes. No day boundary is asserted; the 月破 month boundary follows the source's solar 節.

## Meihua (梅花易數)

`meihua.json` encodes the core 《梅花易數》 tables and rules: 8 trigrams (先天 numbers, elements, line structure), 10 five-element edges, the 旺/衰 lists, 後天 directions, number-to-trigram and moving-line arithmetic, mutual trigrams (with the 「乾坤無互，互其變卦」 alternative), and 體用 allocation, roles, mutuals and the five 體用 relations. 體用 rules apply only to casts with exactly one moving line. No verdicts or timing predictions are encoded.

Witnesses (the work is pre-modern; the text is public domain):
- Primary: the National Library of China scan of the 1925 上海文明書局 print (shelfmark MG/B992.2/25/:1-2), hosted on Wikimedia Commons, which tags it public domain (PD-China). Passages are transcribed from its page images.
- Secondary: Chinese Wikisource juan 1–3 (CC BY-SA 4.0 editorial contributions), cited for variant readings.
- Find aid only: the Chinese Text Project juan 1 transcription (rights not established; same e-text lineage as Wikisource).

File hashes, page locators, variants and notes are in `meihua_sources.json` and `meihua.json`. Only tables, rule structure and short evidence sentences are included. Diagonal directions rest on the printed diagram and the explicit 方道 entries of 〈八卦萬物類占〉; the exact-multiple-of-6 moving line is left unknown.

## Additional Ten Wings texts (說卦傳、繫辭傳、序卦傳、雜卦傳)

`shuogua.json`, `xici.json`, `xugua.json` and `zagua.json` are structured
transcriptions of five owner-captured Chinese Wikisource pages. Together with
the Tuan, Image and Wenyan material in `zhouyi.json`, they provide received
Ten Wings textual coverage for research. They are captured references, not a
critical edition or verified ancient authorship. The ancient works are public
domain; applicable Wikisource editorial contributions and these adaptations
are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Attribution: Chinese Wikisource contributors, through the pinned revision URLs
and source history in the four paired `*_sources.json` files.

Source-use basis: [Wikimedia Foundation Terms of Use, section 7](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use)
(reviewed 2026-12-02). Individual source-page footer, history, talk-page and
imported editorial-material rights were not independently verified; pinned
pages and the local copyright-policy page could not be re-fetched. No claim
of source-specific legal clearance. The separate Zagua 校詁版 has unverified
editorial responsibility and underlying witness; it is labeled as an
alternate source reading and must not be merged with the base text.

2026-12-02 capture/projection audit (#24): ten Wikitext/HTML manifest digests
match after CRLF-to-LF normalization. The 36 captured sections and 205 ordered
text units match the Wikitext projection; 35 sections agree with HTML after
whitespace normalization. The remaining difference is the unlabeled
`[[周易/夬]]` link in Xici lower chapter 2, normalized to 夬 rather than the
HTML page-name display. Changes: remove navigation/markup, resolve links,
trim line edges, and structure the captured section headings and text units.
Preserve glyphs, punctuation, source chapter divisions (including the nine
lower Xici chapters) and explicitly separated variants. No general character
conversion or cross-edition textual emendation. Raw and LF-normalized source
hashes are recorded separately. No inferred trigram lexicon, interpretive
rules or research results are added to these textual datasets.

## Other references

- `de440s.bsp`: NASA JPL DE440s, https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp
- `calendar_reference.json`: Hong Kong Observatory Gregorian–Lunar conversion
  tables, https://www.hko.gov.hk/en/gts/time/conversion1_text.htm ; source
  details recorded in the JSON.

The Zhouyi license statement is not a blanket license for the JPL or HKO
reference files or the Python source code. Their respective source terms apply.

## TWSE total-return index snapshots

`twse_mfi94u_snapshots.json` (when collected) contains original source-native UTF-8 JSON responses from Taiwan Stock Exchange (臺灣證券交易所), [government dataset 11871](https://data.gov.tw/dataset/11871), [Government Open Data License v1.0](https://data.gov.tw/license). Original bodies and SHA-256 hashes are retained with actual request/retrieval times, wrapped in a bounded archive by this project. No official publication timestamps are inferred. Git history may retain older versions even after removal from the current 60-day archive. No provider endorsement implied.

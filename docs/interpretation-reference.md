# Interpretation Research Reference / 解卦研究知識庫索引

**Methodology:** v0.2.5 · [Revision discussion / 修訂討論](https://github.com/cctsao1008/trng-iching/issues/11)

[English methodology](https://github.com/cctsao1008/trng-iching/blob/main/docs/interpretation-methodology.md) · [繁體中文方法論](https://github.com/cctsao1008/trng-iching/blob/main/docs/interpretation-methodology.zh-TW.md)

[English guide](interpretation-guide.md) · [繁中應用指引](interpretation-guide.zh-TW.md)

This index is a retrieval map, not a copy of the underlying knowledge or proof that a source has been read. 本文件用於引導人與 AI 查閱相關文獻、研究成果與卦例；不是完整文獻庫，也不是固定取辭規則。When a source is unavailable, disclose the limitation. Use only materials relevant to the actual question.

## 1. Repository and research hubs

| Resource | Purpose / 用途 |
|---|---|
| [README](https://github.com/cctsao1008/trng-iching/blob/main/README.md) / [繁中](https://github.com/cctsao1008/trng-iching/blob/main/README.zh-TW.md) | Current casting methods, input and record semantics / 起卦方法及紀錄語義 |
| [Zhouyi corpus](https://github.com/cctsao1008/trng-iching/blob/main/data/zhouyi.json) | Received Chinese judgments, line statements and commentaries / 經傳原文；保留異文 |
| [Source metadata](https://github.com/cctsao1008/trng-iching/blob/main/data/zhouyi_sources.json), [attribution](https://github.com/cctsao1008/trng-iching/blob/main/data/LICENSE.md) | Corpus provenance and limitations / 經文來源與授權 |
| [Method profiles](https://github.com/cctsao1008/trng-iching/blob/main/trng_iching/method_profiles.py) | Current line orders and products / 成卦來源及爻位設定；歷史紀錄不可直接套用最新版本 |
| [Calendar reference](https://github.com/cctsao1008/trng-iching/blob/main/data/calendar_reference.json) | HKO calendar cache / 香港天文台曆法參考 |
| [#7](https://github.com/cctsao1008/trng-iching/issues/7) | 天官書、天象與古代天文學 / celestial observation and history |
| [#8](https://github.com/cctsao1008/trng-iching/issues/8) | 古典易學、歷史筮例與出土文獻 / classical and excavated evidence |
| [#10](https://github.com/cctsao1008/trng-iching/issues/10) | 解卦研究歷程、研究比較及案例 / interpretation research history |
| [#11](https://github.com/cctsao1008/trng-iching/issues/11) | 方法論審查、討論與修訂 / methodology review and refinement |

### Zhouyi corpus versions / 經文版本

| Role / 用途 | Corpus blob SHA and pinned source / 資料版本 |
|---|---|
| Historical research baseline / 原研究基準 | [`64ed7276d9467ab99bc7332a8d4addaf30deb69e`](https://github.com/cctsao1008/trng-iching/blob/a3f710369a529c86036056d7752ae516c24106cd/data/zhouyi.json) |
| Collated reference as of 2026-11-30 / 本次校勘版本 | [`7182985d744594ba3c2b1d6ac79ae743340c9283`](https://github.com/cctsao1008/trng-iching/blob/27b596fccf962007d24e5c232116b2153e1f7077/data/zhouyi.json) |

Changes: [402d3d5 — 剝 judgment punctuation](https://github.com/cctsao1008/trng-iching/commit/402d3d57b3be2780ddbedc791febfdba5e345db8) and [27b596f — conversion residues and transcription deviations](https://github.com/cctsao1008/trng-iching/commit/27b596fccf962007d24e5c232116b2153e1f7077). The corpus comparison identified 20 changed text fields across the two commits; 64 hexagrams, 384 ordinary line statements, and 44 annotated line statements remain. The latter comparison used [Kanseki Repository KR1a0001](https://github.com/kanripo/KR1a0001) and a Wang Bi transcription, with two auxiliary modern transcriptions. See source metadata and attribution above for scope and limitations. Neither version is asserted to be a definitive critical edition.

For a new reading, retrieve the current main-branch corpus and record its version when material. For reproduction of earlier research, retain its original pinned baseline; do not silently substitute the newer text. 當時校勘改善經文依據，未變更原 v0.2 方法論或起卦規則；重現歷史研究時仍使用原基準。

## 2. Research checkpoints / 研究索引

| Study | Consult when / 何時查閱 |
|---|---|
| [CR-29A v0.1](https://github.com/cctsao1008/trng-iching/issues/8#issuecomment-7256174723) | 六階段、四轉換說 / original six-step method |
| [CR-29B](https://github.com/cctsao1008/trng-iching/issues/8#issuecomment-7256271157) | 早期案例、來源及限制 / pilot and provenance |
| [CR-29B-2](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256413134) | 求真、求勢、求策、指涉歧義 / question type |
| [CR-29B-3](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256510866) | 統計審查、證據限制；盲測不安排 / review |
| [CR-29C](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256712531) | 本卦、動爻、靜爻、之卦 / structural relationships |
| [CR-29C review](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256763859) | Claude 的獨立審查 / independent review |
| [CR-29C-2](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7256854046) | 考變占、貞悔、穆姜 / classical text selection |
| [CR-29D](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7257538023) | 卦爻辭、彖、大象、小象 / textual functions |
| [CR-29E](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7257686551) | 多動爻、朱熹、季本、尚秉和 / competing traditions |
| [CR-30](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258011406) | 象義關係、情境橋接 / contextual bridge |
| [CR-31](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258152080) | 天文、曆法、自然及理論取辭分布 / celestial context |
| [CR-32](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258295563) | 既有案例與應驗限制 / retrospective outcomes |
| [CR-33 v0.2](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258392971) | 完整方法論 / canonical research synthesis |
| [#12 synthesis](https://github.com/cctsao1008/trng-iching/issues/12#issuecomment-7277453610) | 多動爻、動靜結構、取辭思想及成卦分布 / multiple moving lines, structural and textual focus, formation distributions; historical and ideal mathematical evidence, not efficacy validation |
| [Claude review, 2026-11-30](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7258900587) | 早期多動爻規則建議 / historical proposal |
| [Published-document review](https://github.com/cctsao1008/trng-iching/issues/10#issuecomment-7268090739) | 正式文件獨立審查 / comprehensive review |

### Published revisions / 正式版本

| Version | Release commit | Review / direction | Focus |
| --- | --- | --- | --- |
| v0.2.1 | [9da9ad3](https://github.com/cctsao1008/trng-iching/commit/9da9ad323df14cbfc3eae98313489c3cdce0bcf7) | [#11](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7268437057) | 方法論架構及文件分工 / architecture and refinement |
| v0.2.2 | [4afe370](https://github.com/cctsao1008/trng-iching/commit/4afe3704e8d0e51d90d4db74f17cfc8f608eec28) | [#11](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7268724661) | 古典依據與完整示例 / classical grounding and worked example |
| v0.2.3 | [7df4cc7](https://github.com/cctsao1008/trng-iching/commit/7df4cc7aee08b1997ce2e364653261fbca27c1eb) | [#11](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7269269495) | 多輪對話與開放原則 / multi-turn and openness |
| v0.2.4 | [2cb3350](https://github.com/cctsao1008/trng-iching/commit/2cb3350a22f906a6c02fc2a2aef33785dab30fdc) | [#11](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7269472370) | 獨立通用指引 / standalone Guide |
| v0.2.5 | [ed5b1e1](https://github.com/cctsao1008/trng-iching/commit/ed5b1e17f99a1971058e6a43535f45492b8aa1fc) | [#11](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7269520432) | 術語定義 / terminology completeness |

[Editorial refactoring decision](https://github.com/cctsao1008/trng-iching/issues/11#issuecomment-7269846007) · [Full revision history](https://github.com/cctsao1008/trng-iching/issues/11). The method and standalone Guide remain v0.2.5.

#7 related records: [TC-06](https://github.com/cctsao1008/trng-iching/issues/7#issuecomment-7243588705) and [source-critical supplement](https://github.com/cctsao1008/trng-iching/issues/7#issuecomment-7243728874). Earlier method names and encodings are historical, not current defaults.

## 3. Classical and secondary source map / 文獻索引

| Source | Use and access / 用途及存取 |
|---|---|
| [周易傳注卷一](https://zh.wikisource.org/wiki/周易傳注_(四庫全書本)/卷1) | 承乘廣義及屯六二乘剛例 / positional and polarity relations |
| [左傳杜林合注卷43](https://zh.wikisource.org/zh-hant/左傳杜林合注_(四庫全書本)/卷43) | 昭29 蔡墨論乾之坤用九 / received narrative and commentary |
| [周易函書約存卷七](https://www.shidianguji.com/zh/book/SK0144/chapter/1l9rkgqee1wdg) | 胡煦對二用為占辭的異議 / alternative historical view |
| [易學象數論](https://zh.wikisource.org/zh-hant/易學象數論_(四庫全書本)/全覽) | 納甲、納支配置；與本專案五行設計不同 / traditional assignments |
| [周易 維基文庫](https://zh.wikisource.org/wiki/周易) | Received texts; consult corpus variants and source metadata |
| [周易正義・繫辭上](https://zh.wikisource.org/zh-hant/周易正義/07.02) | 觀象玩辭、觀變玩占；觀象而思的古典依據 / contemplation and consultation |
| [繫辭傳](https://zh.wikisource.org/zh/繫辭傳) | 吉凶、悔吝、无咎及觀象玩辭；電子文本局部查閱 / verdict vocabulary and reflection |
| 王弼《周易略例》[明彖](https://zh.wikisource.org/zh-hant/周易略例/明彖)、[明爻通變](https://zh.wikisource.org/zh-hant/周易略例/明爻通變)、[辯位](https://zh.wikisource.org/zh-hant/周易略例/辯位) | 卦主、爻位及關係工具；非固定吉凶計分 / contextual structural aids |
| [容齋隨筆](https://ctext.org/wiki.pl?chapter=757111&if=gb)、[春秋左傳要義](https://ctext.org/wiki.pl?chapter=74892&if=gb) | 觀之否互體解釋；後世轉引及注疏，尚未直接校勘杜預底本 / later quotations, not direct edition audit |
| [史記・天官書](https://ctext.org/shiji/tian-guan-shu/zh) | 天象、知常察變、天人思想；#7 and CR-31 |
| [左傳傳世電子文本](https://github.com/hanzhaodeng/chinese-ancient-text/blob/master/左傳.json) | Historical narratives; researched blob d87ab054af12b12491f83d27ac6af6bc6760691c; transcription artifacts, not a critical edition |
| [國語卷十](https://zh.wikisource.org/wiki/國語/卷10) | 重耳貞屯悔豫；historic numeric procedure unresolved |
| [易學啟蒙通釋・考變占](https://www.shidianguji.com/zh/book/SK0061/chapter/1l9qr24ok8562) | 朱熹取辭規則及注釋 |
| [御纂周易折中・考變占第四](https://www.eee-learning.com/book/4716) | Cross-reference for the seven rules |
| [季本・易學四同別錄](https://www.eee-learning.com/book/4936) | 貞悔、體用及多動爻取辭異議 |
| [尚秉和・周易古筮考卷五](https://www.diancangwang.cn/xuanxuewushu/3c9b8646363a/492b66879d32.html)、[卷六](https://www.diancangwang.cn/xuanxuewushu/3c9b8646363a/7f8a5261b16a.html)、[卷七](https://www.diancangwang.cn/xuanxuewushu/3c9b8646363a/611d786b230b.html) | Historical case compilation; targeted passages only, incomplete census |
| [Morgan 2017](https://shs.hal.science/halshs-01497223v1) | 日食史料來源、選擇及事後占候；workshop draft, not asserted peer-reviewed |

### Project Sources (owner-provided files, not redistributed)

| File | Research use |
|---|---|
| `ntu-102-1.pdf` — 《大象傳之成書、體例與思想研究》 | 四轉換說、經傳整合及各卦象義；CR-29A/D/30 |
| `穆姜：易学第一女哲.pdf` | 穆姜、德行、艮之八及歷史筮法爭議；CR-29C-2/E/30 |
| `《史記·天官書》“天人之變”思想的易學淵源.pdf` | 朱君毅的易學思想史研究；#7、CR-31 |
| `試論中國古代天文學之性質 .pdf` | 張文東對天文學、授時及星占的歷史觀點；#7、CR-31 |
| `Morgan - 2017 - Fan Ye eclipse records.pdf` | 歷史觀測可靠性及事後詮釋；#7、CR-31/32 |
| `史記 _ 書 _ 天官書 - 中國哲學書電子化計劃.pdf` | Primary text reference / 天官書原文 |
| `《國語  漢英對照》.pdf` | 原始史料候選；相關段落曾未能檢索取得，不視為已讀 |
| `清華大學藏戰國竹簡《筮法》論譚.pdf` | Early casting evidence / 出土文獻；#8 |

The actual PDFs must be supplied or made accessible to the reader; the index neither includes them nor grants access. Other project sources may be consulted when relevant; targeted prior reading is not a full edition collation.

## 4. Retrieval guide / 實際查閱指引

| Reading need | Start with |
|---|---|
| Any cast / 一般卦例 | Standalone Guide + sufficient hexagram information; question or reflective purpose when supplied; reliable classical texts as needed. Project research is optional / 獨立指引與足夠卦象資料，按需查閱可信經文，專案研究非必要依賴 |
| Multiple moving lines / 多動爻 | CR-29C-2, CR-29E and [#12 synthesis](https://github.com/cctsao1008/trng-iching/issues/12#issuecomment-7277453610) |
| Textual disagreement / 經傳差異 | CR-29D |
| Contextual meaning / 情境象義 | CR-30 and relevant thesis passages |
| Calendar or physical domains / 天地曆象 | CR-31 and #7, original method profile |
| Historical precedent / 歷史筮例 | #8 and the actual primary narrative |
| Outcome comparison / 結果比較 | CR-32 and original pre-event record |
| Methodology limits / 方法限制 | CR-29B-3, CR-33, #11 and latest independent review |

```mermaid
flowchart TD
    A["Hexagram + question or reflection"] --> M["Standalone Guide"]
    M --> R["Select relevant reference as needed"]
    R --> T["Classical text / historical sources"]
    R --> N["Astronomy / calendar / domain evidence"]
    R --> C["Prior interpretations and research"]
    T --> I["Contextual interpretation"]
    N --> I
    C --> I
    I --> J["Reader's judgment"]
```

## 5. Using the guide / 指引使用方式

Use the standalone [English Guide](interpretation-guide.md) or [繁體中文指引](interpretation-guide.zh-TW.md) directly. Its optional prompt and multi-turn guidance are maintained there, not repeated in this index. This reference remains optional for research and source retrieval.

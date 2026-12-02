# CR-34 reconciliation log

**Inputs**
- `annotations/claude.json`: SHA-256 `60a2b0ea8833640d7cefaddc12f99cf6379b9be76bfad9b664ccb65b22651444`. It was sealed before ChatGPT's pass and its hash was published in #23 comment 7350823889.
- `annotations/chatgpt.json`: SHA-256 `f34af8152647f5991c070d3a4985354eba67f2fb16e0914c0af02e26092bdcc7`, commit `3ebedc8`.

Both passes validate with 0 errors. `analyze.py diff` reports **64 / 448** passages with any disagreement in units, surface or counts. Output: `annotations/reconciled.json`.

**Procedure**
- Every disagreement was resolved by applying `codebook.md` (frozen at `afbd323`).
- Where the codebook was silent, I adopted one of the consistency rules below. Each rule was applied uniformly, including to one agreed item (061-2).
- No match status, lexicon lookup or score was consulted. Nothing was scored before this file and `reconciled.json` were committed.
- Reconciled by Claude. ChatGPT's independent verification follows in #23.

## Consistency rules used (clarifications, not changes to the frozen codebook)

| Rule | Statement |
| --- | --- |
| R-own | A possessor or locative noun that itself denotes a primary-category concrete image is coded as its own unit (虎 in 虎尾, 井 in 井泥, 鼎 in 鼎耳, 雉 in 雉膏, 邑 in 邑人). The phrase's head is coded separately. Person (H) possessors and proper names are not coded. This follows the codebook's instruction to list every qualifying occurrence and matches agreed items (黃牛之革, 豶豕之牙, 大轝之腹). |
| R-fig | A concrete noun used figuratively is coded and flagged `fig` (codebook §3). |
| R-amb | Where the concrete reading is only one of competing established readings and not clearly primary, the word is not coded. |
| R-verb, R-state | Words functioning as verbs or states are not coded (codebook §2). |
| R-sense | Senses are distinguished: 天 as an agent (Heaven) vs the sky; 頤 as jaws vs nourishment. |
| R-way | 道 is coded only where physical travel on a road is explicit. |
| R-self | 躬 means one's own person (reflexive) and is not coded. |
| R-time | 日中 means noon, a time expression (codebook §2). |
| R-redup | A reduplicated noun counts once. An adjectival reduplication (井井 meaning "orderly") is not counted. |
| Surface | `surface` keeps number, position and possessor modifiers (codebook §3). This affects M0 only. |

## Decisions (all 64 disagreement passages)

| Key | Text | Claude | ChatGPT | Reconciled | Rule / rationale |
| --- | --- | --- | --- | --- | --- |
| 003-5 | 屯其膏；小貞吉，大貞凶。 | — | A 膏→膏 (fig) | A 膏→膏 (fig) | R-fig: concrete noun (fat) used figuratively is coded and flagged (codebook §3 `fig`); Claude omission. |
| 005-J | 有孚，光亨。貞吉，利涉大川。 | — | G 大川→川 | G 大川→川 | Omission by Claude (大川 coded everywhere else). |
| 007-5 | 田有禽，利執言，无咎。長子帥師，弟子輿尸，貞凶。 | A 禽→禽 | G 田→田; A 禽→禽 | A 禽→禽 | R-verb: 田 = hunting (畋), an action; consistent with agreed 040-2 田獲 and 057-4 田獲 (both uncoded). |
| 008-5 | 顯比。王用三敺，失前禽，邑人不誡，吉。 | A 禽→禽 | A 前禽→禽; R 邑→邑 | A 前禽→禽; R 邑→邑 | Surface includes number/position modifier (codebook §3 `surface`). R-own: 邑 in 邑人 is a concrete place noun → coded (consistent with agreed 006-2). |
| 008-6 | 比之无首，凶。 | — | B 首→首 (fig) | B 首→首 (fig) | R-fig (head used figuratively for leader/beginning). |
| 009-1 | 復自道，何其咎，吉。 | — | G 道→道 | — | R-way: 道 coded only where physical travel on a road is explicit (agreed 010-2 履道坦坦); here "return by the way", as in agreed-uncoded 024-J 反復其道. |
| 010-1 | 素履，往无咎。 | — | R 素履→履 | — | R-verb: 履 = treading/conduct, not shoes. |
| 010-3 | 眇能視，跛能履，履虎尾，咥人，凶。武人為于大君。 | A 虎→虎; A 尾→尾 | A 虎尾→尾 | A 虎→虎; A 虎尾→尾 | R-own: a possessor noun that is itself a concrete image is a unit (虎 in 虎尾), as in agreed 黃牛之革 and 豶豕之牙; head of 虎尾 is 尾. |
| 010-4 | 履虎尾，愬愬終吉。 | A 虎→虎; A 尾→尾 | A 虎尾→尾 | A 虎→虎; A 虎尾→尾 | R-own (as 010-3). |
| 010-J | 履虎尾，不咥人，亨。 | A 虎→虎; A 尾→尾 | A 虎尾→尾 | A 虎→虎; A 虎尾→尾 | R-own (as 010-3). |
| 011-1 | 拔茅茹以其彙，征吉。 | P 茅茹→茅+茹 | P 茅茹→茅 | P 茅茹→茅+茹 | R-own: 茅茹 = 茅 and its roots; both concrete → P 茅, P 茹 (same units as Claude). |
| 011-2 | 包荒。用馮河，不遐遺；朋亡。得尚于中行。 | G 河→河 | G 荒→荒; G 河→河 | G 河→河 | R-amb: 包荒 disputed (wasteland vs magnanimity) → 荒 not coded. |
| 011-3 | 无平不陂，无往不復，艱貞无咎。勿恤其孚，于食有福。 | — | G 陂→陂; R 食→食 | — | R-state: 陂 used as a state (no level without tilt); 于食 disputed (food vs eating) → R-amb. |
| 012-1 | 拔茅茹以其彙，貞吉。亨。 | P 茅茹→茅+茹 | P 茅茹→茅 | P 茅茹→茅+茹 | R-own (as 011-1). |
| 012-3 | 包羞。 | — | R 羞→羞 | — | R-amb: 羞 disputed (shame vs offering). |
| 013-2 | 同人于宗，吝。 | — | R 宗→宗 | — | R-amb: 宗 disputed (clan vs ancestral temple). |
| 014-6 | 自天佑之，吉无不利。 | — | C 天→天 | — | R-sense: 天 here is Heaven as agent (佑之), not the sky; 天 coded where the sky is meant (e.g. agreed 044-5 有隕自天). |
| 017-4 | 隨有獲，貞凶。有孚在道，以明，何咎。 | — | G 道→道 | — | R-way (moral Way). |
| 018-J | 元亨。利涉大川。先甲三日，後甲三日。 | — | G 大川→川 | G 大川→川 | Omission by Claude. |
| 021-1 | 屨校滅趾，无咎。 | R 屨→屨; R 校→校; B 趾→趾 | R 校→校; B 趾→趾 | R 校→校; B 趾→趾 | R-verb: 屨 is verbal here (to wear the shackle), cf. 噬嗑 初九. |
| 022-5 | 賁於丘園，束帛戔戔，吝，終吉。 | G 丘園→丘+園; R 束帛→帛 | G 丘→丘; G 園→園; R 束帛→帛 | G 丘園→丘+園; R 束帛→帛 | Same units; binome kept as one surface with split lemma (codebook §3). |
| 025-2 | 不耕穫，不菑畬，則利有攸往。 | — | G 菑→菑; G 畬→畬 | — | R-verb: 菑/畬 used verbally (不菑畬). |
| 025-3 | 无妄之災，或繫之牛，行人之得，邑人之災。 | A 牛→牛 | A 牛→牛; R 邑→邑 | A 牛→牛; R 邑→邑 | R-own: 邑 in 邑人 (as 008-5). |
| 025-5 | 无妄之疾，勿藥有喜。 | — | R 藥→藥 | — | R-verb: 勿藥 verbal. |
| 026-4 | 童牛之告，元吉。 | A 童牛→牛; R 告→告 | A 童牛→牛 | A 童牛→牛 | R-amb: 告 read as 牿 only by emendation; not coded. 牛 kept. |
| 027-2 | 顛頤，拂經，于丘頤，征凶。 | B 頤→頤; G 丘→丘 | G 丘→丘 | G 丘→丘 | R-sense: 頤 as jaws only where physical jaws are meant (agreed 027-1 朵頤, 027-J 觀頤); 顛頤/拂頤/由頤 = nourishment. |
| 027-3 | 拂頤，貞凶，十年勿用，无攸利。 | B 頤→頤 | — | — | R-sense (as 027-2). |
| 027-4 | 顛頤吉，虎視眈眈，其欲逐逐，无咎。 | B 頤→頤; A 虎→虎 | A 虎→虎 (fig) | A 虎→虎 (fig) | R-sense (as 027-2); 虎 flagged figurative. |
| 029-1 | 習坎，入于坎窞，凶。 | G 坎→坎[pit]×2; G 窞→窞 | G 坎窞→坎[pit]+窞 | G 坎→坎[pit]×2; G 窞→窞 | R-redup: 習坎 and 坎窞 are two noun occurrences → n=2 (Claude). |
| 029-3 | 來之坎坎，險且枕，入于坎窞，勿用。 | G 坎→坎[pit]×3; G 窞→窞 | G 坎坎→坎[pit]; G 坎窞→坎[pit]+窞 | G 坎坎→坎[pit]; G 坎窞→坎[pit]+窞 | R-redup: reduplicated 坎坎 counts once; plus 坎窞 → 坎 n=2 (ChatGPT form). |
| 031-3 | 咸其股，執其隨，往吝。 | B 股→股 | B 股→股; B 隨→隨 | B 股→股 | R-amb: 隨 anatomical reading uncertain. |
| 032-4 | 田无禽。 | A 禽→禽 | G 田→田; A 禽→禽 | A 禽→禽 | R-verb (as 007-5). |
| 035-4 | 晉如鼫鼠，貞厲。 | A 鼫鼠→鼠 | A 鼫鼠→鼫鼠 (fig) | A 鼫鼠→鼠 (fig) | Head rule: 鼫鼠 has generic head 鼠 with a kind modifier, parallel to agreed 羝羊→羊 and 豶豕→豕; the whole-name exception covers names without a separable generic head (葛藟, 蒺藜, 莧陸). Figurative flag kept. |
| 035-5 | 悔亡，矢得勿恤，往吉无不利。 | R 矢→矢 | — | — | R-amb: 矢得 vs 失得 reading. |
| 036-3 | 明夷于南狩，得其大首，不可疾貞。 | — | B 大首→首 (fig) | B 大首→首 (fig) | R-fig (head of the enemy chief). |
| 037-2 | 无攸遂，在中饋，貞吉。 | R 饋→饋 | — | — | R-amb: 中饋 denotes the domestic food duty, not an item. |
| 038-6 | 睽孤，見豕負涂，載鬼一車，先張之弧，後說之弧，匪寇婚媾，往遇雨則吉。 | A 豕→豕; G 涂→塗[mud]; R 車→車; R 弧→弧×2; C 雨→雨 | A 豕→豕; G 涂→涂[mud]; R 車→車; R 弧→弧×2; C 雨→雨 | A 豕→豕; G 涂→涂[mud]; R 車→車; R 弧→弧×2; C 雨→雨 | Orthography: primary 涂≡塗 applies only within 塗[road]; mud sense keeps the written character (ChatGPT form). |
| 040-2 | 田獲三狐，得黃矢，貞吉。 | A 狐→狐; R 黃矢→矢+K黃 | A 三狐→狐; R 黃矢→矢+K黃 | A 三狐→狐; R 黃矢→矢+K黃 | Surface includes number modifier. |
| 041-J | 有孚，元吉。无咎，可貞，利有攸往。曷之用？二簋可用享。 | R 簋→簋 | R 二簋→簋 | R 二簋→簋 | Surface includes number modifier. |
| 042-J | 利有攸往。利涉大川。 | — | G 大川→川 | G 大川→川 | Omission by Claude. |
| 046-3 | 升虛邑。 | R 邑→邑 | R 虛邑→邑 | R 虛邑→邑 | Surface includes modifier. |
| 048-1 | 井泥不食，舊井无禽。 | R 井→井×2; G 泥→泥; A 禽→禽 | G 井泥→泥; R 舊井→井; A 禽→禽 | R 井→井; G 井泥→泥; R 舊井→井; A 禽→禽 | R-own: 井 in 井泥 coded; 舊井 → 井 (two units, presence dedups). |
| 048-2 | 井谷射鮒，瓮敝漏。 | R 井→井; G 谷→谷; A 鮒→鮒; R 瓮→瓮 | G 井谷→谷; A 鮒→鮒; R 瓮→瓮 | R 井→井; G 井谷→谷; A 鮒→鮒; R 瓮→瓮 | R-own: 井 in 井谷 coded. |
| 048-6 | 井收勿幕，有孚元吉。 | R 井→井; R 幕→幕 | R 井→井 | R 井→井 | R-verb: 勿幕 verbal (do not cover). |
| 048-J | 改邑不改井，无喪无得，往來井井。汔至亦未繘井。羸其瓶，凶。 | R 邑→邑; R 井→井×2; R 瓶→瓶 | R 邑→邑; R 井→井×4; R 繘→繘; R 瓶→瓶 | R 邑→邑; R 井→井×2; R 瓶→瓶 | R-redup: 往來井井 is adjectival (orderly), not counted → 井 n=2; 繘 verbal (R-verb). |
| 050-3 | 鼎耳革，其行塞，雉膏不食，方雨虧悔，終吉。 | R 鼎→鼎; R 耳→耳; A 雉膏→膏; C 雨→雨 | R 鼎耳→耳; A 雉膏→膏; C 雨→雨 | R 鼎→鼎; R 鼎耳→耳; A 雉→雉; A 雉膏→膏; C 雨→雨 | R-own: 鼎 in 鼎耳 and 雉 in 雉膏 coded. |
| 050-4 | 鼎折足，覆公餗，其刑渥，凶。 | R 鼎→鼎; R 足→足; R 餗→餗 | R 鼎→鼎; R 足→足; R 公餗→餗 | R 鼎→鼎; R 足→足; R 公餗→餗 | Surface includes possessor (公餗); 公 is H. |
| 051-1 | 震來虩虩，後笑言啞啞，吉。 | — | C 震→震[thunder] | C 震→震[thunder] | 震 coded as thunder wherever it is the subject event (consistent with agreed 051-3, 051-4); Claude omission. |
| 051-2 | 震來厲，億喪貝，躋于九陵，勿逐，七日得。 | A 貝→貝; G 九陵→陵 | C 震→震[thunder]; A 貝→貝; G 九陵→陵 | C 震→震[thunder]; A 貝→貝; G 九陵→陵 | As 051-1. |
| 051-5 | 震往來厲，億无喪，有事。 | — | C 震→震[thunder] | C 震→震[thunder] | As 051-1. |
| 051-6 | 震索索，視矍矍，征凶。震不于其躬，于其鄰，无咎。婚媾有言。 | C 震→震[thunder] | C 震→震[thunder]×2; B 躬→躬 | C 震→震[thunder]×2 | As 051-1, n=2. 躬 = one's own person (reflexive) → not coded (R-self; consistent with agreed-uncoded 004-3 不有躬, 039-2 匪躬). |
| 051-J | 亨。震來虩虩，笑言啞啞。震驚百里，不喪匕鬯。 | C 震→震[thunder]×2; R 匕→匕; R 鬯→鬯 | C 震→震[thunder]×2; R 匕鬯→匕+鬯 | C 震→震[thunder]×2; R 匕鬯→匕+鬯 | Same units; binome surface form. |
| 052-2 | 艮其腓，不拯其隨，其心不快。 | B 腓→腓 | B 腓→腓; B 隨→隨 | B 腓→腓 | R-amb (as 031-3). |
| 055-2 | 豐其蔀，日中見斗，往得疑疾，有孚發若，吉。 | C 斗→斗 | R 蔀→蔀; C 日→日; C 斗→斗 | R 蔀→蔀; C 斗→斗 | R 蔀 (covering, primary reading) coded; 日中 = noon, a time expression (R-time). |
| 055-3 | 豐其沛，日中見沬，折其右肱，无咎。 | B 右肱→肱 | R 沛→沛; C 日→日; C 沬→沬; B 右肱→肱 | B 右肱→肱 | R-amb: 沛 and 沬 readings disputed; 日中 (R-time). |
| 055-4 | 豐其蔀，日中見斗，遇其夷主，吉。 | C 斗→斗 | R 蔀→蔀; C 日→日; C 斗→斗 | R 蔀→蔀; C 斗→斗 | As 055-2. |
| 055-J | 亨。王假之，勿憂，宜日中。 | — | C 日→日 | — | R-time: 日中. |
| 056-5 | 射雉一矢亡，終以譽命。 | A 雉→雉; R 矢→矢 | A 雉→雉; R 一矢→矢 | A 雉→雉; R 一矢→矢 | Surface includes number modifier. |
| 056-6 | 鳥焚其巢，旅人先笑後號咷。喪牛于易，凶。 | A 鳥→鳥; A 巢→巢; A 牛→牛 | A 鳥→鳥; R 巢→巢; A 牛→牛 | A 鳥→鳥; A 巢→巢; A 牛→牛 | Category: a nest is an animal product (codebook A), not an artifact. |
| 059-3 | 渙其躬，无悔。 | — | B 躬→躬 (fig) | — | R-self (as 051-6). |
| 059-5 | 渙汗其大號，渙王居，无咎。 | B 汗→汗 (fig) | B 汗→汗 (fig); R 王居→居 | B 汗→汗 (fig) | R-amb: 王居 disputed (residence vs position). |
| 061-2 | 鳴鶴在陰，其子和之，我有好爵，吾與爾靡之。 | A 鶴→鶴; R 爵→爵 | A 鶴→鶴; R 好爵→爵 | A 鶴→鶴 | R-amb applied to an agreed item for consistency: 好爵 disputed (goblet vs rank/emolument) → not coded. |
| 061-6 | 翰音登于天，貞凶。 | C 天→天 | A 翰音→翰音 (fig); C 天→天 | C 天→天 | R-amb: 翰音 disputed metonym. |
| 063-4 | 繻有衣袽，終日戒。 | R 衣袽→衣袽 | R 繻→繻; R 衣袽→袽 | R 衣袽→袽 | R-amb: 繻 disputed (silk vs wet/garment); 衣袽 head 袽 (ChatGPT form). |

## Summary

- Changes from Claude's pass: 37 passages.
- Changes from ChatGPT's pass: 37 passages.
- Per-item rationales are in the table above.
- One agreed item (061-2 好爵) was changed, to apply R-amb consistently.

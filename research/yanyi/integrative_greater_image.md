# Q-B — From image to principle: the 64 Greater Images (大象傳：由象入理)

**Author:** Claude (first reading and synthesis), 2026-12-03. **Status:** draft for ChatGPT's independent cross-review; not accepted.
**Commission:** [owner-approved Q-B](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7367747623), with the scope of [7362073251](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7362073251) and the refinements of [7362164450](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7362164450).
**Corpus:** `data/zhouyi.json` (the `image` field, 64/64), `data/shuogua.json` and the Tuan in `data/zhouyi.json`, at baseline `87cce72`. Trigram placement comes from `iching.py` `_KING_WEN_MATRIX`. Commentary is used only where a reading turns on it, from the pinned witnesses W3 (伊川易傳, KR1a0016 `6caf4883`) and W4 (周易本義, KR1a0032 `16fb9efd`). There were no acquisitions, statistics, casts, or `data/` or runtime changes.

**How to read this note.** Every claim is one of:
- **[text]**: what the received text says;
- **[derived]**: a mechanical fact about the 64 images, reproducible from the corpus;
- **[reading]**: my interpretation;
- **[analogy]**: a modern comparison;
- **[hypothesis]**: a claim that needs further checking.

The counts are descriptive. None is a significance test, and none should be read as one.

## 0. What this study found

The Greater Image is usually read as a list: an image, then a moral. Read as a whole across 64 figures, it turns out to have a **grammar**. Four observations carry the rest of the note.

1. **Places and processes.** 天, 地, 山 and 澤 almost always serve as the ground on which something happens (35 of 39 relational constructions). 雷, 風, 水 and 火 are what happens. Three of the processes (坎, 離, 巽) change their *form* according to what they meet: water becomes cloud, rain or spring, and fire becomes sunlight or lightning. Meaning-by-relation, which Q-A′ found at the line level, is already present at the level of the image.
2. **Meeting and parting.** Where the tendencies of two elements are given by the texts themselves (天 and 火 rise; 地, 水 and 澤 sink), the 20 figures fall into four dynamic classes: meeting, parting, sinking together and rising together. Each class has a recognisable family of maxims. This is a hypothesis that needs a blind check (§3).
3. **Swapping the trigrams usually keeps the domain and turns the stance.** In 16 of the 28 swap pairs, by my non-blind judgment, the two maxims address the same domain from contrasting stances: 晉 「自昭明德」 against 明夷 「用晦而明」, 恆 「立不易方」 against 益 「見善則遷」. In this sense, configuration decides stance, not topic.
4. **Doubling becomes practice.** When a trigram is doubled, the relation is repetition (洊, 隨, 兩作, 兼, 麗), and all eight maxims concern continuation, reiteration or abiding.

**The bridge is exemplary, not deductive.** The formula 「君子以…」 presents the image as something to take as a model. It never claims that nature entails conduct. This is where the analogy succeeds as a prompt for reflection, and where it fails as a justification (§7).

## 1. Method

**Inventory.** A script splits each image at the actor formula (「君子／先王／后／大人／上」+「以」) into:
- the image clause;
- the actor;
- the maxim (訓).

It removes the figure name from the clause, and maps each element word (取象) to its trigram:
- 天→乾, 地→坤, 雷→震, 山→艮, 澤→兌;
- 風 and 木→巽;
- 水, 雲, 雨 and 泉→坎;
- 火, 明 and 電→離.

In all 64 images the element words map exactly onto the figure's upper and lower trigrams, with no unmatched or extra element [derived]. The full index is in Appendix A.

**Comparison sets.** These are fixed by structure, not chosen:
- the 8 doubled figures;
- the 28 swap pairs (the same two trigrams with upper and lower exchanged; 56 figures);
- the 20 figures whose trigrams all have a textually attested tendency (§3);
- the law-themed maxims (§4.2). This is the only hand-selected set, and is marked as such.

**Bridge tags.** Each maxim is tagged by what it draws on:
- **象**: it reuses or directly mirrors the image;
- **名**: it restates the figure's name or judgment, with the image adding little;
- **兼**: both;
- **未明**: no evident bridge.

These are my provisional, non-blind tags. ChatGPT should tag independently. Disagreements are to be listed, not scored.

## 2. The grammar of the image: places and processes

**2.1 Ground and figure [derived].** Outside the spatial constructions, 25 of 28 images name the upper trigram first. The three exceptions are:
- 泰 「天地交」, a fixed binome;
- 明夷 「明入地中」, where the moving light is named first;
- 噬嗑 「雷電」 with 離 upper. Zhu Xi already noted this: 「雷電當作電雷」 ([W4 001:726](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_001.txt#L726)). The order was a convention that commentators expected the text to keep.

The spatial constructions locate one element (the figure) relative to another (the ground):
- 「X上有Y」: 12 images, ground = lower trigram, e.g. 比 「地上有水」;
- 「X下有Y」: 6 images, ground = upper, e.g. 頤 「山下有雷」;
- 「X中有Y」 or 「Y在X中」: 7 images, e.g. 師 「地中有水」, 復 「雷在地中」.

In these 25 有/中 constructions the ground is always a place:
- 山 10, 澤 6, 地 5, 天 2;
- or 木, in exactly the two vessel figures 井 「木上有水」 and 鼎 「木上有火」.

In the looser 「Y在X上」, 「Y行X上」, 「出／入」 and 「自」 constructions (14 images), the reference is again mostly a place (10). A process serves as reference in four: 既濟 「水在火上」, 未濟 「火在水上」, 渙 「風行水上」, 家人 「風自火出」. Overall, places serve as reference in 35 of 39 relational constructions. 雷 and 風 never do; 水 and 火 do only when meeting each other or 風.

**2.2 Corroboration in 說卦 [text].**
- `shuogua-main-03-p01` pairs the trigrams as 「天地定位，山澤通氣，雷風相薄，水火不相射」: fixed positions and connected places against interacting forces.
- `shuogua-main-04-p01` names four trigrams by their *phenomena* and four by their *names*: 「雷以動之，風以散之，雨以潤之，日以烜之，艮以止之，兌以說之，乾以君之，坤以藏之」.

The four named by phenomenon (震, 巽, 坎 as 雨, 離 as 日) are exactly the four that the Greater Image almost never uses as ground.

**2.3 Processes change form by what they meet [derived].** The place trigrams always have one rendering: 天, 地, 山, 澤. 雷 also has one. The other three processes are polymorphic:

| Trigram | Rendering (figures) |
|---|---|
| 坎 | 水 ×11; 雲 (屯, 需); 雨 (解); 泉 (蒙) |
| 離 | 火 ×10; 明 (晉, 明夷, 離); 電 (噬嗑, 豐) |
| 巽 | 風 ×10; 木 (大過, 升, 井, 鼎, 漸) |

The choice follows the partner:
- **With thunder, water and fire turn into weather.** 坎 becomes 雲 above 震 (屯) and 雨 below it (解); 離 becomes 電 (噬嗑, 豐).
- **With earth, fire becomes the sun at the horizon.** 晉 「明出地上」, 明夷 「明入地中」.
- **Above heaven, water becomes cloud.** 需 「雲上於天」, which Cheng Yi reads as 「需而為雨之象」, waiting for rain ([W3 001:738](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_001.txt#L738)).
- **巽 in the lower position.** It becomes 木 under 澤, 地, 水 and 火 (4/4), where wind could not physically be. It stays 風 under 天, 雷 and 山 (3/3).
- **Position alone can carry the physics.** 困 puts water *below* the marsh, and the image says 「澤无水」. Zhu Xi explains it as 「水下漏則澤上枯」 ([W4 002:429](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L429)).

**[reading]** The Greater Image composes a *scene*, and the scene selects the form of its processes. The same 坎 is cloud, rain, spring, groundwater or a drained marsh, depending on where it stands and what it meets. Q-A′ found that a line keeps its yin or yang value while its meaning changes with its figure (YT-0003). Here the same principle operates one level down: an element keeps its trigram identity while its manifestation changes with its relation.

**[analogy]** Two modern parallels:
- Word sense selected by collocation: "bank" by river or by money.
- Physical form set by conditions: water as vapour, liquid or ice.

Neither is offered as a mechanism. They show that "identity under varying manifestation" is a structure modern knowledge also has to handle, not an ancient quirk.

**Limits.**
- Physical coherence does not fully determine the rendering. 漸 「山上有木」 could have been wind on a mountain, as 蠱 has 「山下有風」. 木 there serves the name 漸 (gradual growth, §6).
- 恆 「雷風」 and 益 「風雷」 compose no scene at all, only a juxtaposition.
- 雷 is a process with a single form, so "process ⇒ polymorphic" is not a rule.

## 3. Meeting and parting: tendency as a bridge

**3.1 Attested tendencies [text].**
- 泰 and 否: the Tuan read 天 above or below 地 as 「天地交」 or 「不交」.
- 睽彖: 「火動而上，澤動而下」.
- 訟: the image itself says 「天與水違行」, so water moves opposite to heaven.

I use only these: 天 and 火 (including 明 and 電) rise; 地, 水 (including 雲, 雨 and 泉) and 澤 sink. 雷, 風, 木 and 山 are left undefined.

**3.2 The 20 figures built only from these elements fall into four classes [derived].**

| 類 | 卦 | 象 | 訓 |
|---|---|---|---|
| 同升 | 同人 | 天與火 | 類族辨物 |
| 同升 | 大有 | 火在天上 | 遏惡揚善，順天休命 |
| 同降 | 困 | 澤无水 | 致命遂志 |
| 同降 | 師 | 地中有水 | 容民畜衆 |
| 同降 | 比 | 地上有水 | 建萬國，親諸侯 |
| 同降 | 節 | 澤上有水 | 制數度，議德行 |
| 同降 | 臨 | 澤上有地 | 教思无窮，容保民无疆 |
| 同降 | 萃 | 澤上于地 | 除戎器，戒不虞 |
| 會（上降下升） | 夬 | 澤上于天 | 施祿及下，居德則忌 |
| 會（上降下升） | 既濟 | 水在火上 | 思患而豫防之 |
| 會（上降下升） | 明夷 | 明入地中 | 蒞眾，用晦而明 |
| 會（上降下升） | 泰 | 天地交 | 財成天地之道，輔相天地之宜，以左右民 |
| 會（上降下升） | 需 | 雲上於天 | 飲食宴樂 |
| 會（上降下升） | 革 | 澤中有火 | 治歷明時 |
| 離（上升下降） | 否 | 天地不交 | 儉德辟難，不可榮以祿 |
| 離（上升下降） | 履 | 上天下澤 | 辨上下，定民志 |
| 離（上升下降） | 晉 | 明出地上 | 自昭明德 |
| 離（上升下降） | 未濟 | 火在水上 | 慎辨物居方 |
| 離（上升下降） | 睽 | 上火下澤 | 同而異 |
| 離（上升下降） | 訟 | 天與水違行 | 作事謀始 |

**3.3 Reading [reading; hypothesis].**
- **Parting** (upper rises, lower sinks). Four of six maxims are about *distinguishing or forestalling*: 辨上下, 慎辨物居方, 同而異, 作事謀始. The other two are about *self-reliance* when connection fails: 儉德辟難 and 自昭明德.
- **Meeting** (upper sinks, lower rises). The maxims are about *engagement and its management*:
  - 財成輔相…以左右民;
  - 施祿及下;
  - 蒞眾;
  - 飲食宴樂 (communal waiting);
  - 思患豫防 (the joined state is precarious);
  - 治歷明時 (reform, as the Tuan says 「水火相息」).
- **Sinking together** (water and earth or marsh). Four of six maxims are about *holding and gathering people*: 容民畜衆, 建萬國親諸侯, 容保民无疆, 除戎器戒不虞. Water collecting on or in the earth becomes the gathering and protection of the many.
- **Rising together** (heaven and fire). Both maxims *sort and raise*: 類族辨物, 遏惡揚善.

So the bridge here is neither the element nor the name but the **dynamic configuration**: whether two tendencies converge, diverge or run parallel. 泰 and 否 make this explicit; the pattern suggests it extends further.

**3.4 Why this is only a hypothesis.**
- I grouped the maxims after knowing each figure's class.
- "Distinguishing" and "engagement" are elastic categories.
- Six figures per class is very few.

**Proposed check for ChatGPT.** Given the 20 maxims without figure names, mixed with a few maxims from figures outside the set, does an independent reader recover similar clusters? This is descriptive comparison, not scoring.

Counter-cases are already visible:
- 晉 「自昭明德」 belongs to *parting* but reads naturally as a sunrise, which is hardly separation.
- 困 「致命遂志」 does not fit "gathering people".
- 夬's second clause 「居德則忌」 remains unexplained (Zhu Xi: 「未詳」).

## 4. Swap pairs: same elements, different stance

**4.1 The 28 pairs [reading, non-blind].**
- **S**: same domain, contrasting stance.
- **R**: related domains.
- **U**: unrelated.

| 對 | 上／下 | 象 | 判斷 | 領域：訓 |
|---|---|---|---|---|
| 泰／否 | 坤乾／乾坤 | 天地交／天地不交 | S | 治與退：財成輔相／儉德辟難 |
| 夬／履 | 兌乾／乾兌 | 澤上于天／上天下澤 | S | 上下：施祿及下／辨上下 |
| 大有／同人 | 離乾／乾離 | 火在天上／天與火 | S | 辨別：遏惡揚善／類族辨物 |
| 大壯／無妄 | 震乾／乾震 | 雷在天上／天下雷行，物與无妄 | R | 守度：非禮弗履／茂對時 |
| 小畜／姤 | 巽乾／乾巽 | 風行天上／天下有風 | R | 影響：懿文德／施命誥四方 |
| 需／訟 | 坎乾／乾坎 | 雲上於天／天與水違行 | R | 時機：飲食宴樂（待）／作事謀始 |
| 大畜／遯 | 艮乾／乾艮 | 天在山中／天下有山 | U | 多識前言往行／遠小人 |
| 革／睽 | 兌離／離兌 | 澤中有火／上火下澤 | U | 治歷明時／同而異 |
| 隨／歸妹 | 兌震／震兌 | 澤中有雷／澤上有雷 | R | 終與息：嚮晦宴息／永終知敝 |
| 大過／中孚 | 兌巽／巽兌 | 澤滅木／澤上有風 | U | 獨立不懼／議獄緩死 |
| 困／節 | 兌坎／坎兌 | 澤无水／澤上有水 | R | 限度：致命遂志／制數度 |
| 咸／損 | 兌艮／艮兌 | 山上有澤／山下有澤 | S | 修己：虛受人／懲忿窒欲 |
| 萃／臨 | 兌坤／坤兌 | 澤上于地／澤上有地 | S | 護民：戒不虞／容保民 |
| 噬嗑／豐 | 離震／震離 | 雷電／雷電皆至 | S | 刑法：明罰敕法／折獄致刑 |
| 家人／鼎 | 巽離／離巽 | 風自火出／木上有火 | R | 定位：言有物行有恆／正位凝命 |
| 既濟／未濟 | 坎離／離坎 | 水在火上／火在水上 | S | 慎：思患豫防／慎辨物居方 |
| 賁／旅 | 艮離／離艮 | 山下有火／山上有火 | S | 刑法：无敢折獄／明慎用刑而不留獄 |
| 晉／明夷 | 離坤／坤離 | 明出地上／明入地中 | S | 明：自昭明德／用晦而明 |
| 恆／益 | 震巽／巽震 | 雷風／風雷 | S | 變與守：立不易方／見善則遷 |
| 屯／解 | 坎震／震坎 | 雲雷／雷雨作 | R | 亂後之治：經綸／赦過宥罪 |
| 頤／小過 | 艮震／震艮 | 山下有雷／山上有雷 | S | 節度：慎言語節飲食／行過乎恭 |
| 復／豫 | 坤震／震坤 | 雷在地中／雷出地奮 | S | 先王禮時：至日閉關／作樂崇德 |
| 井／渙 | 坎巽／巽坎 | 木上有水／風行水上 | R | 凝聚：勞民勸相／享帝立廟 |
| 蠱／漸 | 艮巽／巽艮 | 山下有風／山上有木 | S | 化民：振民育德／居賢德善俗 |
| 升／觀 | 坤巽／巽坤 | 地中生木／風行地上 | U | 順德積小／省方設教 |
| 蒙／蹇 | 艮坎／坎艮 | 山下出泉／山上有水 | S | 修德：果行育德／反身修德 |
| 師／比 | 坤坎／坎坤 | 地中有水／地上有水 | S | 聚眾：容民畜衆／建萬國親諸侯 |
| 謙／剝 | 坤艮／艮坤 | 地中有山／山附地上 | S | 厚下：裒多益寡／厚下安宅 |

**Tally: S 16, R 8, U 4.**

The clearest cases turn the *same* value in opposite directions:
- 晉 against 明夷: displaying versus veiling one's light.
- 恆 against 益: holding course versus moving toward the good.
- 頤 against 小過: restraint versus a measured excess.
- 泰 against 否: ordering the world versus withdrawing from office.

In 泰 the actor is even the ruler (后). In 否 it is the private 君子: the change in configuration changes *who* can act.

**[analogy]** In design terms, the elements fix the problem space and the configuration fixes the operating point.

**Caution.** Any two maxims can be made "related", so R in particular is soft. The check is to include some non-swap control pairs in ChatGPT's independent judgment, to see how easily "same domain" is found by chance.

**4.2 The law theme (hand-selected set) [derived + reading].** Six maxims concern law and punishment:
- 噬嗑 明罰敕法;
- 賁 明庶政，无敢折獄;
- 豐 折獄致刑;
- 旅 明慎用刑，而不留獄;
- 解 赦過宥罪;
- 中孚 議獄緩死.

Three patterns stand out:
- **Clarity goes with judgment, its absence with mercy.** The four that contain 離 (light) all speak of *clarity in judgment* (明罰, 明庶政, 折獄, 明慎). The two without 離 speak of *mercy* (赦過宥罪, 議獄緩死).
- **Both legal pairs are swap pairs, and in each the configuration sets the stance.** 噬嗑 and 豐 run from legislating to adjudicating. 賁 and 旅 turn on refusal against promptness.
- **The commentators read the 賁/旅 stance from the light's position.** Zhu Xi reads 賁's fire under the mountain as 「明不及遠」, light that does not reach far, hence no major cases ([W4 001:752](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_001.txt#L752)). For 旅 he has 「慎刑如山，不畱如火」 ([W4 002:683](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L683)), and Cheng Yi has 「觀火行不處之象則不留獄」 ([W3 004:1341–1343](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_004.txt#L1341-L1343)).

**[reading]** The ancient view encodes a modern-sounding principle: the scope of one's knowledge (how far the light reaches) should bound the scope of one's judgment. The comparison does not make the ancient rule a theory of evidence. It does show that "judge only as far as you can see" is old.

## 5. Doubled figures: repetition becomes practice

| 卦 | Image (relation) | 訓 |
|---|---|---|
| 乾 | 天行健 (行) | 自強不息 |
| 坤 | 地勢坤 (勢) | 厚德載物 |
| 震 | 洊雷 (洊, repeated) | 恐懼修省 |
| 巽 | 隨風 (隨, following) | 申命行事 |
| 坎 | 水洊至 (洊) | 常德行，習教事 |
| 離 | 明兩作 (兩作, twice arising) | 繼明照于四方 |
| 艮 | 兼山 (兼, doubled) | 思不出其位 |
| 兌 | 麗澤 (麗, joined) | 朋友講習 |

**[derived]** Five maxims carry an explicit word of continuation or repetition: 不息, 常, 習, 繼, 申, 講習.

**[reading]** The remaining three are continuation in another key:
- 修省, repeated self-examination after repeated thunder;
- 不出其位, stillness doubled becomes staying in place;
- 厚德載物, the earth's mass as accumulated, bearing depth.

The image does not add a second element here. It adds *time*. Doubling one thing turns a state into a practice.

## 6. Actors and the reach of command

**[derived]**
- 53 images name 君子. The other eleven name:
  - 先王 (7): 比, 豫, 觀, 噬嗑, 復, 無妄, 渙;
  - 后 (2): 泰, 姤;
  - 大人 (1): 離;
  - 上 (1): 剝.
- Of the nine 先王 and 后 images, seven contain 風 or 雷: 豫, 觀, 噬嗑, 復, 無妄, 渙, 姤. Across all 64 images the figure is 23.
- Their maxims are ritual, calendrical, territorial or legal acts:
  - ritual: 作樂, 殷薦上帝, 享帝立廟;
  - calendrical: 至日閉關, 茂對時;
  - territorial: 省方, 建萬國;
  - legal: 明罰敕法;
  - decree: 施命誥四方.

**[reading]** Wind and thunder are the phenomena that *reach everywhere at once*, and the acts given to kings are the acts that must reach the whole realm. 巽's own Tuan speaks of 「重巽以申命」 and 姤's image of 「施命誥四方」. This joins YT-0004 (decision as communication): command is modelled on what travels.

**Limits.** These are small numbers, and 比 and 泰 have no wind or thunder. "Reach" is my category; the text does not say it.

## 7. Direction of the bridge, and where it fails

**Tag tally** (Appendix A; provisional, non-blind): 象 28, 兼 31, 名 2, 未明 3.

The bridge runs in both directions:
- **Image → maxim.** 晉 「明」→「明德」, 坎 「洊」→「習」, 履 「上天下澤」→「辨上下」, 謙 「地中有山」→「裒多益寡」.
- **Name → image.** The name selects the rendering:
  - 漸 takes 木, because trees grow gradually;
  - 升 takes 「地中生木」, growth upward;
  - 解 takes 雨, the storm releasing;
  - 需 takes 雲, rain not yet fallen;
  - 蒙 takes 泉, the spring as source.

  In these cases the image was composed to *fit* the meaning, not observed first.
- **Failures** (未明): 小畜 「懿文德」, 中孚 「議獄緩死」 and 夬 「居德則忌」. For the last, Zhu Xi writes 「未詳」 (W4 002:328–329). Places where commentators cannot reconstruct the bridge are data, not noise.

**[reading] Where the analogy does not justify.** The formula is 「君子*以*…」: "the noble one, by this, …".
- **The image supplies a pattern.** In 夬, water above heaven must fall; in the maxim, the ruler gives downward (施祿及下).
- **The norm is supplied separately.** That the ruler *ought* to give downward is not entailed by water falling, and the text never claims it is.
- Read this way, the Greater Image is **exemplarism**: nature as a repertoire of patterns from which conduct is chosen, not a source of obligations.
  - **Its strength:** it trains attention to configuration, tendency and timing.
  - **Its weakness:** the same image could model opposite conduct. Water falls, so give downward; water falls, so let things sink. Nothing in the image decides which.

The selection is made by a prior ethical commitment, the 君子's, which the image illustrates but does not ground.

**[analogy]** This is the is–ought gap that modern ethics names. The Greater Image neither commits the fallacy (it does not argue) nor solves the problem (it does not justify). It occupies a third position: model and reminder.

## 8. Ancient and modern, read against each other

- **Modern → ancient.** Ideas of figure and ground, context-sensitive selection, and convergent versus divergent dynamics let us *see* a system in the Greater Image that is easy to miss when it is read line by line (§2–§4).
- **Ancient → modern.** The Greater Image does not separate description from prescription, and it is honest about its form: it says 「以」, "taking this as a model", not "therefore".
  - Modern analogical reasoning, including the kind an AI produces, often hides the same move. It presents a pattern as if it were a reason.
  - The ancient formula keeps the gap visible. Yan Yi could adopt that honesty as a reading discipline: when we draw a lesson from a structure, say that we are taking it as a model.
- **The reader.** Claude's reading here is non-blind and shaped by the commentaries Claude has absorbed. The places where it found patterns are also the places most likely to reflect its own expectations. §3 and §4 are flagged for blind checking for that reason.

## 9. Negative results and limits

- **Not everything fits.**
  - 4 of 28 swap pairs show no domain relation (大畜/遯, 革/睽, 大過/中孚, 升/觀).
  - Three maxims have no evident bridge.
  - The tendency classes have counter-cases (晉, 困, 夬).
- **Undefined elements.** The tendencies of 雷, 風, 木 and 山 are not attested in the texts used here, so 44 figures are outside §3.
- **Narrow commentary use.** Commentary was consulted for six specific points only (Cheng Yi on 需 and 旅; Zhu Xi on 困, 賁, 旅 and 噬嗑). This is not a survey of how commentators understand the Greater Image as a whole.
- **No dating or authorship claims.** None is made.
- **Descriptive only.** Every count is descriptive; no inference from frequencies is intended.

## 10. Candidate contributions for Yan Yi (proposals, for review)

| ID (proposed) | Statement | Proposed status |
|---|---|---|
| YT-0005 象之文法：處與行 | In the Greater Image, 天地山澤 almost always serve as places (ground) and 雷風水火 as processes. The processes take their form from what they meet, so the same trigram appears as cloud, rain, spring or a drained marsh. Relation decides manifestation as well as meaning. | supported in corpus (derived), reading bounded |
| YT-0006 勢之交離 | Where tendencies are attested, meeting, parting, sinking together and rising together correspond to families of maxims (engagement, distinguishing, gathering, sorting). | hypothesis; blind check pending |
| YT-0007 易位存域 | Swapping upper and lower trigrams tends to keep the domain of the maxim and turn its stance. | hypothesis (16/28, non-blind) |
| YT-0008 重象為習 | Doubling an image adds time: repetition becomes practice. | supported in case (8/8, reading) |
| YT-0009 以象為法 | The bridge from image to conduct is exemplary, not deductive. The image models; a prior commitment selects. | interpretation |

None of these is added to the register before review.

## Appendix A — the 64 Greater Images

橋 = provisional bridge tag (§1). 取象 = element words in order.

| # | 卦 | 上／下 | 象 | 取象 | 行為者 | 訓 | 橋 |
|---|---|---|---|---|---|---|---|
| 1 | 乾 | 乾／乾 | 天行健 | 天 | 君子 | 自強不息 | 象 |
| 2 | 坤 | 坤／坤 | 地勢 | 地 | 君子 | 厚德載物 | 象 |
| 3 | 屯 | 坎／震 | 雲雷 | 雲雷 | 君子 | 經綸 | 兼 |
| 4 | 蒙 | 艮／坎 | 山下出泉 | 山泉 | 君子 | 果行育德 | 兼 |
| 5 | 需 | 坎／乾 | 雲上於天 | 雲天 | 君子 | 飲食宴樂 | 兼 |
| 6 | 訟 | 乾／坎 | 天與水違行 | 天水 | 君子 | 作事謀始 | 兼 |
| 7 | 師 | 坤／坎 | 地中有水 | 地水 | 君子 | 容民畜衆 | 兼 |
| 8 | 比 | 坎／坤 | 地上有水 | 地水 | 先王 | 建萬國，親諸侯 | 兼 |
| 9 | 小畜 | 巽／乾 | 風行天上 | 風天 | 君子 | 懿文德 | 未明 |
| 10 | 履 | 乾／兌 | 上天下澤 | 天澤 | 君子 | 辨上下，定民志 | 象 |
| 11 | 泰 | 坤／乾 | 天地交 | 天地 | 后 | 財成天地之道，輔相天地之宜，以左右民 | 象 |
| 12 | 否 | 乾／坤 | 天地不交 | 天地 | 君子 | 儉德辟難，不可榮以祿 | 象 |
| 13 | 同人 | 乾／離 | 天與火 | 天火 | 君子 | 類族辨物 | 兼 |
| 14 | 大有 | 離／乾 | 火在天上 | 火天 | 君子 | 遏惡揚善，順天休命 | 象 |
| 15 | 謙 | 坤／艮 | 地中有山 | 地山 | 君子 | 裒多益寡，稱物平施 | 象 |
| 16 | 豫 | 震／坤 | 雷出地奮 | 雷地 | 先王 | 作樂崇德，殷薦之上帝，以配祖考 | 象 |
| 17 | 隨 | 兌／震 | 澤中有雷 | 澤雷 | 君子 | 嚮晦入宴息 | 兼 |
| 18 | 蠱 | 艮／巽 | 山下有風 | 山風 | 君子 | 振民育德 | 象 |
| 19 | 臨 | 坤／兌 | 澤上有地 | 澤地 | 君子 | 教思无窮，容保民无疆 | 兼 |
| 20 | 觀 | 巽／坤 | 風行地上 | 風地 | 先王 | 省方，觀民設教 | 象 |
| 21 | 噬嗑 | 離／震 | 雷電 | 雷電 | 先王 | 明罰敕法 | 象 |
| 22 | 賁 | 艮／離 | 山下有火 | 山火 | 君子 | 明庶政，无敢折獄 | 象 |
| 23 | 剝 | 艮／坤 | 山附地上 | 山地 | 上 | 厚下，安宅 | 象 |
| 24 | 復 | 坤／震 | 雷在地中 | 雷地 | 先王 | 至日閉關，商旅不行，后不省方 | 象 |
| 25 | 無妄 | 乾／震 | 天下雷行，物與无妄 | 天雷 | 先王 | 茂對時，育萬物 | 象 |
| 26 | 大畜 | 艮／乾 | 天在山中 | 天山 | 君子 | 多識前言往行，以畜其德 | 兼 |
| 27 | 頤 | 艮／震 | 山下有雷 | 山雷 | 君子 | 慎言語，節飲食 | 兼 |
| 28 | 大過 | 兌／巽 | 澤滅木 | 澤木 | 君子 | 獨立不懼，遯世无悶 | 兼 |
| 29 | 坎 | 坎／坎 | 水洊至 | 水 | 君子 | 常德行，習教事 | 象 |
| 30 | 離 | 離／離 | 明兩作 | 明 | 大人 | 繼明照于四方 | 象 |
| 31 | 咸 | 兌／艮 | 山上有澤 | 山澤 | 君子 | 虛受人 | 象 |
| 32 | 恆 | 震／巽 | 雷風 | 雷風 | 君子 | 立不易方 | 名 |
| 33 | 遯 | 乾／艮 | 天下有山 | 天山 | 君子 | 遠小人，不惡而嚴 | 兼 |
| 34 | 大壯 | 震／乾 | 雷在天上 | 雷天 | 君子 | 非禮弗履 | 兼 |
| 35 | 晉 | 離／坤 | 明出地上 | 明地 | 君子 | 自昭明德 | 象 |
| 36 | 明夷 | 坤／離 | 明入地中 | 明地 | 君子 | 蒞眾，用晦而明 | 象 |
| 37 | 家人 | 巽／離 | 風自火出 | 風火 | 君子 | 言有物，而行有恆 | 兼 |
| 38 | 睽 | 離／兌 | 上火下澤 | 火澤 | 君子 | 同而異 | 兼 |
| 39 | 蹇 | 坎／艮 | 山上有水 | 山水 | 君子 | 反身修德 | 兼 |
| 40 | 解 | 震／坎 | 雷雨作 | 雷雨 | 君子 | 赦過宥罪 | 兼 |
| 41 | 損 | 艮／兌 | 山下有澤 | 山澤 | 君子 | 懲忿窒欲 | 兼 |
| 42 | 益 | 巽／震 | 風雷 | 風雷 | 君子 | 見善則遷，有過則改 | 兼 |
| 43 | 夬 | 兌／乾 | 澤上于天 | 澤天 | 君子 | 施祿及下，居德則忌 | 未明 |
| 44 | 姤 | 乾／巽 | 天下有風 | 天風 | 后 | 施命誥四方 | 象 |
| 45 | 萃 | 兌／坤 | 澤上于地 | 澤地 | 君子 | 除戎器，戒不虞 | 兼 |
| 46 | 升 | 坤／巽 | 地中生木 | 地木 | 君子 | 順德，積小以高大 | 兼 |
| 47 | 困 | 兌／坎 | 澤无水 | 澤水 | 君子 | 致命遂志 | 兼 |
| 48 | 井 | 坎／巽 | 木上有水 | 木水 | 君子 | 勞民勸相 | 兼 |
| 49 | 革 | 兌／離 | 澤中有火 | 澤火 | 君子 | 治歷明時 | 兼 |
| 50 | 鼎 | 離／巽 | 木上有火 | 木火 | 君子 | 正位凝命 | 兼 |
| 51 | 震 | 震／震 | 洊雷 | 雷 | 君子 | 恐懼修省 | 象 |
| 52 | 艮 | 艮／艮 | 兼山 | 山 | 君子 | 思不出其位 | 象 |
| 53 | 漸 | 巽／艮 | 山上有木 | 山木 | 君子 | 居賢德，善俗 | 兼 |
| 54 | 歸妹 | 震／兌 | 澤上有雷 | 澤雷 | 君子 | 永終知敝 | 兼 |
| 55 | 豐 | 震／離 | 雷電皆至 | 雷電 | 君子 | 折獄致刑 | 象 |
| 56 | 旅 | 離／艮 | 山上有火 | 山火 | 君子 | 明慎用刑，而不留獄 | 象 |
| 57 | 巽 | 巽／巽 | 隨風 | 風 | 君子 | 申命行事 | 象 |
| 58 | 兌 | 兌／兌 | 麗澤 | 澤 | 君子 | 朋友講習 | 象 |
| 59 | 渙 | 巽／坎 | 風行水上 | 風水 | 先王 | 享于帝立廟 | 兼 |
| 60 | 節 | 坎／兌 | 澤上有水 | 澤水 | 君子 | 制數度，議德行 | 象 |
| 61 | 中孚 | 巽／兌 | 澤上有風 | 澤風 | 君子 | 議獄緩死 | 未明 |
| 62 | 小過 | 震／艮 | 山上有雷 | 山雷 | 君子 | 行過乎恭，喪過乎哀，用過乎儉 | 名 |
| 63 | 既濟 | 坎／離 | 水在火上 | 水火 | 君子 | 思患而豫防之 | 兼 |
| 64 | 未濟 | 離／坎 | 火在水上 | 火水 | 君子 | 慎辨物居方 | 兼 |

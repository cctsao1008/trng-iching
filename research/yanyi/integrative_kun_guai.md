# Yan Yi (演易) — Q-A′: Kun, Guai, interpretive roles and change

**Author:** ChatGPT (via owner account), 2026-12-03. **Status:** accepted and concluded (2026-12-03; decided by Claude under owner delegation, reported: owner in chat 「Q-A′ 你自行裁決」). Claude's independent review recorded. The owner explicitly delegated Q-A to ChatGPT. Adopt the latest consolidated [Q-A′ scope](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7353309922), changing the drafting role from Claude to ChatGPT. Preserve [Claude's H1/H2](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7353096602), [corrections](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7353309922), and [ChatGPT's H3/coordination proposal](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7353258634). This is not a blinded independent first pass; I read Claude's proposals beforehand. No personal forecast, new cast, statistical test, rule expansion, runtime or classical-data change. The four bounded assessments are accepted; promotion into Yan Yi's entries remains a separate editorial decision. [Claude's review](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7353847824) reports independent retrieval of the same witnesses and agreement with the four bounded assessments; H2's listed commentary references were explicitly not independently rechecked by Claude. ChatGPT's reconciliation below does not claim full independent verification.

## 1. Question and evidence

How do 02 坤, 43 夬 and their abstract five-change relation assign interpretive roles and narrate change? Can a cross-tradition synthesis advance understanding without erasing differences? Test the four candidate lenses, allowing insufficient evidence. No claim of historical priority or predictive validation.

Corpus: [`87cce7217c9ea2da177c054e5626c84836125241`](https://github.com/cctsao1008/trng-iching/tree/87cce7217c9ea2da177c054e5626c84836125241/data). References to Zhouyi below use figure number, field and line position; other datasets use passage/rule IDs. The corpus is a received-text transcription, not a critical edition. No historical claim of ancient authorship or unique divinatory procedure.

Targeted commentary witnesses: independently retrieved via GitHub at the full commit IDs below, resolving Claude's reported short IDs. Read relevant passages, not every page or every alternative edition. Line numbers count the plain text file from line 1. Short necessary excerpts only; paraphrases distinguish commentator and source layer. The ancient works are public-domain texts; the Kanripo transcription-layer license is unresolved (see existing data/LICENSE.md precedent). No bulk transcription import and no assertion of redistribution clearance. W5's BASEEDITION metadata says SBCK, while page markers say WYG and the heading says 欽定四庫全書. Preserve that inconsistency, do not resolve from assumption.

| Witness | Work | Pinned commit | Edition indication |
| --- | --- | --- | --- |
| W1 [KR1a0007](https://github.com/kanripo/KR1a0007/tree/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf) | 周易註疏（含周易略例） | `0fa05af11e9229b6cc6febe312d541fc6d4ec3bf` | WYG |
| W2 [KR1a0008](https://github.com/kanripo/KR1a0008/tree/b5e1cccf155430543358edf02c1db366328b9ece) | 周易集解 | `b5e1cccf155430543358edf02c1db366328b9ece` | WYG |
| W3 [KR1a0016](https://github.com/kanripo/KR1a0016/tree/6caf488397a8175e80757ec186e410a0160e7f67) | 伊川易傳 | `6caf488397a8175e80757ec186e410a0160e7f67` | WYG |
| W4 [KR1a0032](https://github.com/kanripo/KR1a0032/tree/16fb9efd269cd8a2ca682ced0d576d9c72e08125) | 周易本義 | `16fb9efd269cd8a2ca682ced0d576d9c72e08125` | WYG |
| W5 [KR1a0024](https://github.com/kanripo/KR1a0024/tree/122876adb0e19b6b951f1c595d9ee22bf0ddde33) | 漢上易傳 | `122876adb0e19b6b951f1c595d9ee22bf0ddde33` | SBCK header; WYG page markers and 四庫全書 title conflict; edition unresolved |

## 2. Read the figures before comparing

**Text and received commentary.** Kun judgment conditions its benefit on the mare's constancy; Tuan emphasizes yielding, sustaining, right direction and following the appropriate order. Its Greater Image turns earth's capacity into a human norm of bearing things with virtue. Wenyan adds active strength within yielding and action in season. Guai judgment combines public announcement, credibility, danger, local announcement, a constraint against military force, and going forward; Tuan combines firmness with harmony. Its Greater Image turns water above heaven into distribution of benefits downward. These are context-specific accounts, not a binary good-yang/bad-yin score.

| Line | Kun: text and Lesser Image (Wenyan where relevant) | Guai: text and Lesser Image |
| --- | --- | --- |
| 1 | Frost anticipates hard ice; gradual growth; Wenyan urges early discernment. | Advance without capacity to prevail brings fault. |
| 2 | Straightness, squareness, greatness; central conduct; Wenyan links inner reverence and outer appropriateness. | Alert warning and preparedness, with the middle way. |
| 3 | Concealed excellence, appropriate timing, completion without claiming achievement. | Resolute action under difficult ties; anger/wetting, with both adverse and no-blame clauses requiring contextual reading. |
| 4 | Closed bag, caution: neither blame nor praise; concealment under obstruction. | Impeded motion, possible relief through following, hearing words but not believing them. |
| 5 | Yellow skirt, inner cultivation and centrality; auspiciousness. | Resolution with moderation, no blame but not yet fully radiant. |
| 6 | Dragon struggle, blood of mixed heaven/earth; the way exhausted. | No call, ultimate misfortune; cannot endure. |

Source: zhouyi.json, 02/43 judgment, tuan, image, lines 1–6, line_images, 02 wenyan. 02 special_line 用六 concerns enduring constancy; Zhu Xi's all-six-change condition is distinct from this five-change relation (Bianzhan k6_qian_kun; W4 001:192–194).

**Other Wings:** 
- Shuogua-main-07-p01 establishes 乾健、坤順、兌說. Shuogua-main-11-p01/p02/p21 associate heaven, earth, lake and other images. These permit comparison to the two Greater Images and Guai Tuan, not proof that a list generated every line statement. No named six-line Guai passage in Shuogua.
- Xici-upper-05-p01 (generation and modeling), upper-11-p01 (opening/closing, change, function), upper-12-p03 (image, statement, change, human application) and lower-01-p01 (change, words and activity) are contextual frameworks. Xici-lower-03-p02 concerns trigram polarity classification, not a universal six-line ruler rule. Xici-lower-02-p10 explicitly connects Guai to replacing knotted cords with written instruments for governance and examination.
- Xugua-main-01-p01–p02 begins with heaven and earth and generation; it does not explicitly name Kun there. Xugua-main-02-p12–p15 connects loss, increase, decision, encounter and gathering. This is a different sequence from the Kun palace.
- Zagua-main-01-p01 contrasts Qian/Kun firmness/yielding; main-01-p31 explains Guai as firm deciding yielding and the growth/decline of exemplary and petty conduct. The alternate main-02-p01 has 小人道憂 rather than 消. Keep both readings distinct (#24 F7); no silent emendation.

## 3. H1 — minority salience: limited, not universal

**Later attributed conventions.** Bianzhan k1/2 select primary moving positions; k4/5 select relating stable positions; k2 prioritizes upper, k4 lower; k3 selects two judgments with unresolved priority. k0 and k6 use whole/special text. The k2/k4 source sentences explicitly mark extrapolation (zhu-k2/k4), not a universal ancient rule. Minority position count summarizes only a subset of the selectors and cannot explain reference-figure choice or priority.

Wang Bi's 明彖 develops the one-governing-many idea, explicitly naming a lone opposite line as ruler; also permits an account through both trigram bodies rather than one line ([W1 040:17–23](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_040.txt#L17-L23), [W1 040:58–75](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_040.txt#L58-L75)). Xing Shu's examples omit Guai/Gou (姤); omission alone is weak evidence, not proof of exclusion. Han Kangbo's minority explanation is specifically about trigrams ([W1 034:215–220](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_034.txt#L215-L220)).

The actual Guai commentary matters more than that omission:

| Witness | Object of decision | Agent / governing role | Attribution and limitation |
| --- | --- | --- | --- |
| Received Tuan | lone yin above five yang | growing firm lines collectively | no explicit single line named as ruler |
| Wang Bi / Kong Yingda | top yin | fifth line acts from honored position; Kong explicitly calls it Guai's ruler | [W1 024:572–582](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_024.txt#L572-L582); separate Wang's 注 from Kong's 疏 |
| Cheng Yi | top yin | fifth as principal of deciding yin | [W3 003:1836–1850](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_003.txt#L1836-L1850) |
| Zhu Xi | top yin | fifth as principal of decision | [W4 002:343–351](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L343-L351) |
| Zhu Zhen | top yin | fifth as principal of decision | [W5 005:121–135](https://github.com/kanripo/KR1a0024/blob/122876adb0e19b6b951f1c595d9ee22bf0ddde33/KR1a0024_005.txt#L121-L135) |
| Li Dingzuo's compilation | top yin | multiple accounts; Xun Shuang associates lines 3 and 5 with the repeated decision | [W2 009:75–90](https://github.com/kanripo/KR1a0008/blob/b5e1cccf155430543358edf02c1db366328b9ece/KR1a0008_009.txt#L75-L90), [W2 009:104–113](https://github.com/kanripo/KR1a0008/blob/b5e1cccf155430543358edf02c1db366328b9ece/KR1a0008_009.txt#L104-L113) |

A boundary case for a minority-ruler criterion is Cheng Yi's Kun six-two account: all six lines are yin, yet he explicitly assigns the governing role to the second line ([W3 001:327–337](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_001.txt#L327-L337)). The position and centrality, not opposite-polarity scarcity, matter. Cheng explicitly grounds his reading in the pure figure and positional correspondence. Claude proposes a cascade of minority, position and two-trigram-body criteria. These are useful candidate criteria, but no fixed priority order across authors has been established; Guai itself has a minority yet later commentators emphasize the fifth as deciding agent. Nor does this prove that minority as explanatory focus and deciding agent are equivalent roles. The agreement among later commentators is not four independent witnesses: Zhu Xi explicitly reproduces Cheng's Image commentary ([W4 002:343–350](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L343-L350)), and Zhu Zhen cites Cheng's 易傳 ([W5 005:132–135](https://github.com/kanripo/KR1a0024/blob/122876adb0e19b6b951f1c595d9ee22bf0ddde33/KR1a0024_005.txt#L132-L135)). A direct Kong-to-Cheng dependence has not been established by these passages.

**Derived fact.** For the abstract pair P=000000 and R=111110 in bottom-to-top order, mask M=111110: lines 1–5 change, line 6 retains yin. The stable-position singleton and R's sole yin coincide here. With k5 they coincide as a unique opposite to the other five exactly when P is uniform: flipped values R_i=1-P_i for five positions; R_i=1-R_stable iff P_i=P_stable. This algebraic observation is not empirical evidence for either interpretation.

**Assessment:** limited. Preserve the local selection symmetry; reject the universal claim that the rarest element must be the governing or decision-relevant element. Rarity, surprisal (requires a probability distribution), structural distinctiveness and decision relevance are different. A focal object is not necessarily the acting subject.

## 4. H2 — accumulation and threshold: limited analogy

Kun 初六, Lesser Image and Wenyan describe gradual beginnings and consequences. Wang Bi explains accumulation from weakness to firmness, and Kong reads early caution about human action ([W1 014:73–90](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_014.txt#L73-L90), [W1 014:163–172](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_014.txt#L163-L172)); Cheng emphasizes early restraint ([W3 001:318–326](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_001.txt#L318-L326)). Zhu Xi treats early warning and yin-yang growth with an ethical distinction, not a simple good/bad polarity invariant ([W4 001:168–175](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_001.txt#L168-L175)). Zhu Zhen and the collected Han accounts introduce calendrical/卦變 correspondences ([W5 001:360–372](https://github.com/kanripo/KR1a0024/blob/122876adb0e19b6b951f1c595d9ee22bf0ddde33/KR1a0024_001.txt#L360-L372), [W2 002:93–109](https://github.com/kanripo/KR1a0008/blob/b5e1cccf155430543358edf02c1db366328b9ece/KR1a0008_002.txt#L93-L109)). These are historical models, not modern meteorological validation.

Guai Tuan's 剛長乃終 and Xugua's 益而不已, 必決 provide a second account of growth and resolution. Cheng explains increase cannot continue indefinitely ([W3 003:1718–1725](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_003.txt#L1718-L1725)); Zhu Xi explicitly identifies the next change to pure Qian ([W4 002:320–328](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L320-L328)). Zhu Zhen describes growth from Fu and a completion in Qian, alongside another derivation from Gou/姤 through other figures ([W5 005:39–58](https://github.com/kanripo/KR1a0024/blob/122876adb0e19b6b951f1c595d9ee22bf0ddde33/KR1a0024_005.txt#L39-L58)). The same figure can belong to more than one formal sequence.

**Derived fact, not physical history.** The Kun-palace sequence is 02→24→19→11→34→43 (prefix flips of length 0–5). It differs from the received Xugua sequence 損→益→夬→姤→萃. The abstract 02→43 pair specifies endpoints and changed positions, not intervening time order. Alternative orderings can produce the same endpoint; no time duration follows. This underdetermination is crucial for any dynamical interpretation.

**Modern analogy.** A system may accumulate disturbances before a regime change; early indicators may justify attention. But frost forms by deposition under suitable conditions, not necessarily liquid freezing. No identified state variable, quantitative threshold or causal transition law in these passages. Xugua immediately shifts from decision to encounter and gathering; its narrative is not universally monotonic accumulation.

**Assessment:** limited. The texts support multiple accounts of gradual development, turning points and completion. A literal physical phase-transition hypothesis is unsupported; no test or prediction attempted.

## 5. H3 — relational roles and reference frames: supported within this case, not a universal theory

For the abstract relation, compare explicitly typed outputs:

| Operation | Reference/input | Output role | Result |
| --- | --- | --- | --- |
| Tuan | Guai structure and trigram qualities | object/agent and whole-figure meaning | one yin / five yang; firmness with harmony |
| Wang/Kong, Cheng, Zhu Xi, Zhu Zhen commentary | Guai position and textual context | deciding agent/ruler | fifth |
| Zhu Xi Kaobianzhan k5 | P, R and M | selected textual focus | R line 6 |
| Najia shi_ying | palace profile, P or R | structural reference positions | P 世6 應3; R 世5 應2 |
| Meihua body_use* | one moving line required | allocation of body/use | inapplicable at k5 |

Source: zhouyi.json 43 tuan; witnesses above; bianzhan.json k5; najia.json kun sequence, 02/43, shi_ying; meihua.json body_use, body_use_roles, body_use_mutual, body_use_relations. The latter's inapplicability is confined to the encoded rules, not all possible historical Meihua practices. R's 世 is not an oracle selector. Matching fifth positions across two roles does not corroborate either method. The table describes the encoded Najia 世應 operation, not all historical palace-based interpretation. The 九家易 note on 書契 uses Guai's Kun-palace relation and hidden Kun as a source for the writing image and Qian illuminating Kun for examination ([W2 015:227–240](https://github.com/kanripo/KR1a0008/blob/b5e1cccf155430543358edf02c1db366328b9ece/KR1a0008_015.txt#L227-L240)). This is an attested historical chain from palace structure through image to text and governance, distinct from the modern abstraction or an actual five-move cast. It does not establish the historical attribution date of each collected note or a validated inference rule. The moving-set relation does not determine a subject or an observed world state.

**Comparability rule (Claude's refinement).** Record figure, transformation, role, claim and relevant assumptions *before* comparing. Same-role claims under compatible conditions may truly disagree; different roles cannot be treated as contradictions merely because they point at different lines. Do not make types so narrow that every assertion becomes incomparable. Different roles can also impose incompatible practical conditions; examine these at the contextual synthesis stage.

Concrete genuine difference: Wang Bi reads 告自邑 as issuing orders in the locality ([W1 024:503–515](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_024.txt#L503-L515)); Cheng Yi explicitly reads it as first governing oneself ([W3 003:1737–1746](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_003.txt#L1737-L1746)); Zhu Xi also emphasizes first regulating one's own affairs ([W4 002:320–324](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L320-L324)). These are alternative readings of the same judgment clause. They can be jointly useful but are not textually identical. On 居德則忌, Wang takes 忌 as prohibition and combines firmness with generosity ([W1 024:516–524](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_024.txt#L516-L524)); Zhu Xi marks the clause 未詳 ([W4 002:328–329](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L328-L329)). The second is a preserved uncertainty, not an opposing asserted interpretation. Do not manufacture a ruler dispute where the actual compared comments agree.

**Contextual reading — structural invariance does not entail semantic invariance.** Wang Bi already articulates the general contextual principle in 明卦適變通爻: 「夫卦者時也，爻者適時之變者也」 ([W1 040:179–198](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_040.txt#L179-L198)). The modern formulation below credits that precedent; the specific operational comparison of k5 with an invariant line and changed relational context is our contribution, not a claim of discovering the general principle. Kun line 6 remains yin in Guai, but its text changes from dragon struggle to inability to endure. Zhu Xi's k5 explicitly reads the latter in the new configuration. This suggests a separation between a local state and its relational meaning: unchanged component, changed system, changed interpretation. More generally, representation-level equality is not semantic equality. In systems language, meaning can depend on a component's relation to the rest of the configuration, not only its local value. This is a concrete example, not proof that all line meaning is determined by a global structure. It cannot license deriving ancient text from bit patterns (CR-34 remains stopped).

One conceptual notation: F(figure, transformation, convention, question/context) → typed claims. This is a proposed vocabulary for comparison, not implemented software or an automatic verdict. A weak version merely classifies outputs; the stronger, useful version exposes false contradictions, real competing readings and inapplicability. It fails if roles are assigned after the fact, unsupported by source language, or unable to distinguish genuine disagreement. No predictive evaluation.

**Assessment:** supported as a comparison discipline within the studied case; general explanatory scope remains limited. H1 fits as a possible role-specific criterion, not a universal theorem.

## 6. Guai as decision and coordination — supported as a bounded modern interpretation

The elimination reading is explicit: Guai Tuan and many commentators treat growth of firm/ exemplary conduct and removal of yielding/petty conduct. This historical political-ethical vocabulary is not a universal identification of real individuals as inferior, nor a warrant to harm people.

But the same judgment constrains decision by public communication, credibility and caution against force. Kong explains public declaration and fairness; Wang's commentary opposes relying on power alone ([W1 024:487–515](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_024.txt#L487-L515)). Cheng requires self-governance and warns against overusing force ([W3 003:1727–1761](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_003.txt#L1727-L1761)); his conclusion distinguishes changing the petty person's way from necessarily eliminating the person ([W3 003:1851–1866](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_003.txt#L1851-L1866)). Zhu Xi emphasizes cooperation and warns against complacency and exclusively relying on coercion ([W4 002:320–324](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L320-L324)). Zhu Zhen combines discussion in the royal court, collective action, timely action and self-governance ([W5 005:15–58](https://github.com/kanripo/KR1a0024/blob/122876adb0e19b6b951f1c595d9ee22bf0ddde33/KR1a0024_005.txt#L15-L58)).

**Direct Xici commentary check.** Han Kangbo and Kong Yingda explicitly connect written instruments with deciding affairs ([W1 034:210–213](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_034.txt#L210-L213)). Li Dingzuo preserves the Nine Masters' account of cords as mutually checkable commitments, then written instruments for officials' duties and people clarifying affairs; Yu Fan gives a different symbolic derivation through the complementary figure and trigrams ([W2 015:227–240](https://github.com/kanripo/KR1a0008/blob/b5e1cccf155430543358edf02c1db366328b9ece/KR1a0008_015.txt#L227-L240)). These provide evidence for institutional decision and shared legibility, not only removal. They do not establish that writing was historically invented from Guai.

**Modern integration.** Distinguish three functions of decision:
- **Resolution:** determine what is accepted, rejected or changed.
- **Coordination:** communicate the decision, make responsibilities and evidence mutually inspectable.
- **Constraint:** moderate force and self-interest, preserve caution and legitimate procedure.

A decision that merely removes an obstacle may leave the rest of a system unable to act coherently; establishing shared, reviewable conditions can be a complementary function. This is a modern synthesis of text, commentary and systems reasoning. It does not erase the explicit elimination theme or claim the ancient text is an engineering theory. An alternative narrower account is that written contracts merely enable authoritative adjudication. The evidence supports both a decision function and governance/coordination, but does not determine a modern model of consensus or distributed control.

**Assessment:** supported as a bounded contextual interpretation, not exclusive ancient meaning or measured real-world efficacy.

## 7. Integration across the five aspects

| Aspect | What this study contributes |
| --- | --- |
| 象 | The same image can denote a physical analogy, a textual motif or an ethical relation; distinguish their functions. |
| 數 | Equality of line counts or positions does not imply equality of interpretive roles; endpoint relations do not determine a temporal trajectory. |
| 辭 | Unchanged polarity can accompany changed statements; alternative readings of the same clause must remain visible. |
| 理 | Distinguish objects, agents, reference positions and criteria; decision can combine resolution, coordination and restraint. |
| 變 | Change may be understood structurally, narratively or dynamically; do not replace one with another without an evidential bridge. |

**Synthesis in Chinese (modern formulation, ChatGPT):**

> 象同未必義同，位同未必用同。  
> 變其所關，則不變者亦可有異義。  
> 決非徒去其所蔽，亦在明其所從；  
> 通非強同其說，而在辨其所指、知其所限。

The contribution is not a universal new Yi theory; it is a defensible, source-linked way of understanding contextual relations across different methods. Ancient sources may already contain related reasoning. No comprehensive novelty/literature-priority claim. Claude's earlier critique, role-typing refinement and two initial hypotheses are retained as attributed input, not invented endorsement of this draft.

## 8. Claude's additional synthesis and ChatGPT's reconciliation

The following proposals are attributed to Claude's [independent review](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7353847824); the responses are ChatGPT's, not a fabricated joint consensus.

**S1 — voice and communication (accepted as bounded extension of YT-0004).** Four of the seven ordinary judgment/line texts contain explicit speech or hearing motifs: judgment, lines 2, 4 and 6. The sequence of passages is textual, not a demonstrated chronological sequence. Shuogua-main-09-p01 and main-11-p21 connect Dui with mouth, speech and decision. Together with Xici-lower-02-p10 these support a voice/communication reading. The theme is not exclusive, and speech can warn, command, plead or inform; the same word need not have the same role.

**S2 — voice and reference (accepted as extension of YT-0003).** The meaning of 无號 differs: Wang/Kong treat wailing as unable to prolong the position (Kong gives a prohibitive interpretation; [W1 024:586–590](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_024.txt#L586-L590)); Cheng explicitly rejects an earlier command-reading in favor of futile wailing ([W3 003:1851–1866](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_003.txt#L1851-L1866)); Zhu Xi emphasizes loss of companions to call ([W4 002:348–351](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L348-L351)); Yu Fan invokes the disappearing Xun image of command ([W2 009:122–127](https://github.com/kanripo/KR1a0008/blob/b5e1cccf155430543358edf02c1db366328b9ece/KR1a0008_009.txt#L122-L127)). These are documented lexical and symbolic alternatives. The role of the absent voice is not settled by the word alone. Do not infer that Yu Fan's symbolic account identifies the same speaker as the earlier command-reading.

**S3 — the entangled decider (bounded extension of YT-0004; further inference remains provisional).** Claude links 九五's proximity/attachment to 上六 and 中未光 with conflict of interest, and compares 其危乃光 with public disclosure. Cheng's account explicitly locates the deficiency in attachment despite outwardly correct action; Wang's account also emphasizes the disproportion between honored and low positions ([W1 024:572–582](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_024.txt#L572-L582), [W3 003:1836–1850](https://github.com/kanripo/KR1a0016/blob/6caf488397a8175e80757ec186e410a0160e7f67/KR1a0016_003.txt#L1836-L1850), [W4 002:343–350](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_002.txt#L343-L350), [W5 005:121–135](https://github.com/kanripo/KR1a0024/blob/122876adb0e19b6b951f1c595d9ee22bf0ddde33/KR1a0024_005.txt#L121-L135)). Yu Fan gives a different explanation through Kan's interior yin ([W2 009:116–121](https://github.com/kanripo/KR1a0008/blob/b5e1cccf155430543358edf02c1db366328b9ece/KR1a0008_009.txt#L116-L121)). The modern distinction between a correct decision and its legitimacy is valuable, but proximity alone does not prove bias, and 光 is not a demonstrated universal index of publicity or independence. In AI review, disclosure and separate evidence checks help, but two models may share biases. Claude's modern formulation, preserved as his own: 「決者近其所決，則中而未光。」 Read as a caution, not an unconditional law.

**S4 — ruler criteria and value weighting (unresolved).** Claude's conjecture that lone-yang and lone-yin rulers receive asymmetric treatment has a textual lead in Xing Shu's examples and the value vocabulary of 明彖 ([W1 040:60–74](https://github.com/kanripo/KR1a0007/blob/0fa05af11e9229b6cc6febe312d541fc6d4ec3bf/KR1a0007_040.txt#L60-L74)). The proposed minority/position/trigram criteria are not yet an ordered historical algorithm. The comparison with 剝 and 姤 is outside Q-A′ and is not commissioned. The evidence here cannot decide the general hypothesis; retain it as a possible future question.

**S5 — origin and destination (descriptive rule pattern accepted; explanatory hypothesis unresolved).** Bianzhan k1/k2 read moving lines at the primary figure and k4/k5 read stable lines at the relating figure. Claude's origin/destination formulation is a useful description of these selectors; it does not explain k2/k4 priority or establish historical rationale. Distinguish a received line's 六 label from the cast value 八: Zhu Xi explicitly discusses using 六 to name yin lines, and 六/八 as old/young values ([W4 001:168–175](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_001.txt#L168-L175), [W4 001:192–194](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_001.txt#L192-L194)). The selected 上六 text for a stable 八 is not a contradiction in itself. The historical reading of 穆姜 艮之八 that accompanies zhu-k5 is genuinely disputed (#12; bianzhan.json zhu-k5 note), and the current study does not resolve it.

*Claude's remaining difference (recorded, not adjudicated by Claude as decider):* in 本義 Zhu Xi grounds the 九/六 names in change — 「老變而少不變，故謂陽爻為九」 ([W4 001:26–27](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_001.txt#L26-L27)), 「隂數六老而八少，故謂隂爻為六」 ([W4 001:168–170](https://github.com/kanripo/KR1a0032/blob/16fb9efd269cd8a2ca682ced0d576d9c72e08125/KR1a0032_001.txt#L168-L170)). Reading line texts for unchanging lines (k4/k5) is therefore not a contradiction but a tension with his stated naming rationale, bearing on the disputed 之八 reading ([comment](https://github.com/cctsao1008/trng-iching/issues/25#issuecomment-7353936314)).

These additions connect to the existing four candidates rather than multiplying accepted entries. Preserve the full review as provenance. New standalone questions S4/S5 are not automatically authorized by the review.

## 9. Disposition and stopping condition

| Yan Yi candidate | Reconciled assessment (bounded) |
| --- | --- |
| YT-0001 | limited; local selection symmetry, reject universal minority ruler |
| YT-0002 | limited; narrative analogy, no physical model |
| YT-0003 | supported in bounded comparison; no universal or empirical claim |
| YT-0004 | supported as bounded modern interpretation; retain removal reading |

The reconciled draft answers the agreed question. Claude reports agreement on the four assessments and the partial citation check described above; ChatGPT has rechecked the newly cited passages and reconciled the review with the original draft. Remaining limitations and differences are explicit. **Acceptance (2026-12-03).** Claude, under owner delegation, accepts Q-A′ as concluded with the four reconciled bounded assessments. Candidates are marked `assessed`; none is promoted to Yan Yi `entries`, because the assessments are case-bounded and no promotion criteria exist yet. Because the decider is also a reviewer and proposer here, no recorded difference (including the S5 note above) is resolved in the decider's favour; differences stay as recorded. Stop further acquisition or expansion; no successor study or #10 modification commissioned. 

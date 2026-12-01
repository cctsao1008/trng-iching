"""Interpretation References: source lookups and deterministic derivations for a formed cast.

Optional Human View projection (``--traditions``). It reads the published reference
datasets and their paired source files; it never changes the cast record, selects a
用神, weighs strength or issues a verdict. Display names below are presentation labels
for dataset identifiers, not reference data.
"""
import json
from datetime import datetime

from human_view import DATA, _block, _variant_rows, _width

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
_ELEMENT = {"wood": "木", "fire": "火", "earth": "土", "metal": "金", "water": "水"}
_RELATIVE = {"sibling": "兄弟", "offspring": "子孫", "wealth": "妻財", "officer": "官鬼", "parent": "父母"}
_SPIRIT = {"qinglong": "青龍", "zhuque": "朱雀", "gouchen": "勾陳",
           "tengshe": "螣蛇", "baihu": "白虎", "xuanwu": "玄武"}
_STAGE = {"pure": "八純", "gen1": "一世", "gen2": "二世", "gen3": "三世", "gen4": "四世",
          "gen5": "五世", "wandering": "遊魂", "returning": "歸魂"}
_PALACE = {"qian": "乾", "dui": "兌", "li": "離", "zhen": "震", "xun": "巽", "kan": "坎", "gen": "艮", "kun": "坤"}
_FIGURE = {"primary": "本卦", "relating": "之卦"}


def _load(name, schema):
    data = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
    sources = json.loads((DATA / f"{name}_sources.json").read_text(encoding="utf-8"))
    if data.get("schema_version") != schema or sources.get("dataset") != name:
        raise ValueError(f"Unsupported {name} reference data")
    return data, sources["sources"]


class _Refs:
    """Collect the source references and passages of the records actually used.

    Each reference must resolve in the dataset's paired source file and each passage ID
    in the dataset's passages; otherwise rendering fails rather than citing nothing.
    """

    def __init__(self, sources, passages=()):
        self.sources, self.items = sources, {}
        self.passages, self.used = {p["id"]: p for p in passages}, []

    def add(self, refs):
        for ref in refs:
            if ref["source_id"] not in self.sources:
                raise ValueError(f"Unresolved source reference {ref['source_id']}")
            locators = self.items.setdefault(ref["source_id"], [])
            if ref["locator"] not in locators:
                locators.append(ref["locator"])

    def record(self, item):
        """Add the evidence of one dataset record: its source_refs and passage_ids."""
        self.add(item.get("source_refs", []))
        for pid in item.get("passage_ids", []):
            if pid not in self.passages:
                raise ValueError(f"Unresolved passage {pid}")
            if pid not in self.used:
                self.used.append(pid)
                self.add(self.passages[pid]["source_refs"])

    def summary(self, ids=False):
        """Short work list: each title once; with ``ids``, the source IDs cited for it."""
        works = {}
        for sid in self.items:
            works.setdefault(self.sources[sid]["title"], []).append(sid)
        return "; ".join(f"{title} [{', '.join(i)}]" if ids else title for title, i in works.items())

    def detail(self):
        """Every locator on its own row, grouped by source, then the passages used."""
        rows = []
        for source_id, locators in self.items.items():
            rows.append(f"    {source_id} — {self.sources[source_id]['title']}")
            rows.extend(f"      {locator}" for locator in locators)
        if self.used:
            rows.append("    Passages")
            for pid in self.used:
                passage, tags = self.passages[pid], []
                if any("Normalized transcription" in n for n in passage.get("notes", [])):
                    tags.append("normalized transcription")
                if passage.get("variants"):
                    count = len(passage["variants"])
                    tags.append(f"{count} variant{'s' if count > 1 else ''}")
                rows.append(f"      {pid}" + (f" ({', '.join(tags)})" if tags else ""))
        return rows


_LABEL = 13  # display columns for aligned field labels


def _kv(label, value, indent=2, width=_LABEL):
    """One aligned "label : value" row; an empty label continues the previous field."""
    head = " " * indent + label + " " * max(width - _width(label), 0)
    return _block(head + (": " if label else "  "), value)


def _table(header, body):
    """Fixed columns measured in terminal display width (East Asian wide = 2)."""
    widths = [max(_width(row[i]) for row in [header, *body]) for i in range(len(header))]
    return [("  " + "  ".join(c + " " * (widths[i] - _width(c)) for i, c in enumerate(row))).rstrip()
            for row in [header, *body]]


def _status(status):
    """Dataset status means verification against the cited sources, not divinatory efficacy."""
    return f"source-{status}" if status in ("verified", "unverified") else status


# Shorter display wording for Bianzhan limitations; the dataset keeps the full text.
_CAVEAT = {
    "朱熹 states that no classical text supports this rule; it is extrapolated by analogy"
    " (「經傳無文，今以例推之當如此」).":
        "Zhu Xi's extrapolation by analogy: 「經傳無文，今以例推之當如此」",
    "「以内卦為貞外卦為悔」 assigns 貞/悔 to the inner and outer trigrams for reading the judgment;"
    " it is not a text-selection priority.":
        "「以内卦為貞外卦為悔」: inner/outer trigram as 貞/悔 for reading; not a selection priority",
    "The primary judgment is 貞 and the relating judgment 悔. Which leads (「前十卦主貞後十卦主悔」) depends on"
    " the order of 朱熹's 卦變圖, which has not been verified; priority is therefore unknown, not equal.":
        "本卦 is 貞, 之卦 悔; which leads (「前十卦主貞後十卦主悔」) depends on 朱熹's 卦變圖 order, not yet verified",
}


def _bits(values, *, relating=False):
    return [1 if v in ((7, 6) if relating else (7, 9)) else 0 for v in values]


# ---------------------------------------------------------------------------
# Zhouyi passages selected under Zhu Xi's 考變占
# ---------------------------------------------------------------------------

def _bianzhan_rows(h, text_shown, footer):
    corpus = json.loads((DATA / "zhouyi.json").read_text(encoding="utf-8"))
    pages = json.loads((DATA / "zhouyi_sources.json").read_text(encoding="utf-8"))["pages"]
    if corpus["schema_version"] != "0.1.0" or len(corpus["hexagrams"]) != 64 or len(pages) != 64:
        raise ValueError("Unsupported classical text corpus")
    data, sources = _load("bianzhan", "0.3.0")
    refs = _Refs(sources, data.get("passages", []))
    convention = data["conventions"][0]
    moving = h["moving_lines"]
    numbers = {"primary": h["primary"]["number"], "relating": h["relating"]["number"]}
    for figure, number in numbers.items():
        entry, page = corpus["hexagrams"][number - 1], pages[number - 1]
        if entry["number"] != number or page["number"] != number or entry["name"] != page["name"]:
            raise ValueError("Classical text identity mismatch")

    def matches(when):
        return (when["moving_count"] == len(moving)
                and numbers["primary"] in when.get("primary_in", [numbers["primary"]])
                and numbers["primary"] not in when.get("primary_not_in", []))

    found = [rule for rule in convention["rules"] if matches(rule["when"])]
    if len(found) != 1:
        raise ValueError("Bianzhan rule selection is not unique")
    rule = found[0]
    refs.record(convention)
    refs.record(rule)

    # Passages already printed by Classical Text / 周易 (--text).
    shown = set()
    if text_shown:
        shown.add(("judgment", numbers["primary"], None))
        shown.update(("line", numbers["primary"], p) for p in moving)
        if numbers["relating"] != numbers["primary"]:
            shown.add(("judgment", numbers["relating"], None))
        if len(moving) == 6:
            shown.add(("special", numbers["primary"], None))

    K = len(moving)
    selected, texts, figures, line_sets = [], [], [], {}
    in_text = " — in Classical Text"
    for selector in rule["selectors"]:
        number = numbers[selector["figure"]]
        entry = corpus["hexagrams"][number - 1]
        figure = f"{_FIGURE[selector['figure']]} {number:02d} {entry['name']}"
        figures.append(number)
        kind = selector["text_kind"]
        # A passage Classical Text already prints, with its commentary, is listed by
        # label only; everything else is printed in full with its commentary.
        if kind == "judgment":
            seen = ("judgment", number, None) in shown
            selected.append(f"{figure} 卦辭" + (in_text if seen else ""))
            if not seen:
                texts.extend(_block(f"  {figure} 卦辭：", entry["judgment"]))
                texts.extend(_block("      彖：", entry["tuan"]))
                texts.extend(_block("      象：", entry["image"]))
        elif kind == "special_line":
            special = entry["special_line"]
            if special is None:
                raise ValueError("Selected special line is missing")
            seen = ("special", number, None) in shown
            selected.append(f"{figure} {special['label']}" + (in_text if seen else ""))
            if not seen:
                texts.extend(_block(f"  {figure} {special['label']}：", special["text"]))
                texts.extend("    " + r for r in _variant_rows(special))
                texts.extend(_block("      象：", special["image"]))
        elif kind == "line":
            stable = selector["lines"]["kind"] != "moving"
            positions = [p for p in range(1, 7) if p not in moving] if stable else moving
            labels = [entry["lines"][p - 1]["label"] for p in positions]
            line_sets[selector["id"]] = (entry, positions)
            seen_all = all(("line", number, p) in shown for p in positions)
            selected.append(f"{figure} " + "、".join(labels)
                            + (" (stable lines)" if stable else " (moving lines)") + (in_text if seen_all else ""))
            for p in positions:
                line = entry["lines"][p - 1]
                if line["position"] != p:
                    raise ValueError("Classical line position mismatch")
                if ("line", number, p) in shown:
                    continue
                texts.extend(_block(f"  {line['label']}：", line["text"]))
                texts.extend("    " + r for r in _variant_rows(line))
                texts.extend(_block("      象：", entry["line_images"][p - 1]))
        else:
            raise ValueError("Unsupported Bianzhan selector")
    priority = rule["priority"]
    if priority["mode"] == "line_position":
        entry, positions = line_sets[priority["selector_id"]]
        order = sorted(positions, reverse=priority["direction"] == "upper")
        labels = [entry["lines"][p - 1]["label"] for p in order]
        priority_text = (f"{entry['name']} {labels[0]} leads, then {'、'.join(labels[1:])}"
                         f" ({priority['direction']} line first)")
    else:
        priority_text = {"unknown": "unknown in the source (not equal weight)"}.get(priority["mode"],
                                                                                   "N/A (single selection)")
    rows = ["", "Bianzhan / 變占"]
    rows += _kv("Convention", f"{convention['name']} (one convention)")
    rows += _kv("Rule", f"{rule['id']} · {K} moving line{'s' if K != 1 else ''} · {_status(rule['status'])}")
    for i, item in enumerate(selected):
        rows += _kv("Selected" if i == 0 else "", item)
    rows += _kv("Priority", priority_text)
    for note in rule.get("limitations", []):
        rows += _kv("Caveat", _CAVEAT.get(note, note))
    for number in dict.fromkeys(n for n in figures if n in (1, 2)):
        rows += _kv("文言", f"not shown — {pages[number - 1]['url']}")
    if texts:
        rows += [""] + texts
    footer.append(("Zhouyi / 周易", "see Classical Text" if text_shown else "; ".join(
        f"Chinese Wikisource 周易 {corpus['hexagrams'][n - 1]['name']} (oldid {pages[n - 1]['revision']})"
        for n in dict.fromkeys(figures)), None))
    footer.append(("Bianzhan / 變占", refs, refs))
    return rows


# ---------------------------------------------------------------------------
# 梅花易數: mutual trigrams for every K; 體用 only for exactly one moving line
# ---------------------------------------------------------------------------

def _meihua_rows(h, footer):
    data, sources = _load("meihua", "0.3.0")
    refs = _Refs(sources, data["passages"])
    convention = data["conventions"][0]
    rules = {r["id"]: r for r in convention["rules"]}
    trigrams = {tuple(t["lines_bottom_to_top"]): t for t in data["trigrams"]}
    relations = {r["id"]: r for r in data["tables"]["body_use_relations"]["rows"]}
    generates = {(e["from"], e["to"]) for e in data["element_relations"]["generates"]}
    overcomes = {(e["from"], e["to"]) for e in data["element_relations"]["overcomes"]}
    values = h["lines_bottom_to_top"]
    lines, changed = _bits(values), _bits(values, relating=True)
    moving = h["moving_lines"]

    def name(t):
        refs.record(t)  # trigram line structure and element
        return f"{t['name']}{_ELEMENT[t['element']]}"

    def mutual(bits):
        return trigrams[tuple(bits[2:5])], trigrams[tuple(bits[1:4])]

    upper_mutual, lower_mutual = mutual(lines)
    rows = ["", "Meihua / 梅花易數"]
    rows += _kv("Convention", convention["name"])
    rows += _kv("Mutual 互卦", f"上互 {name(upper_mutual)} · 下互 {name(lower_mutual)}"
                               f" (all casts; {_status(rules['mutual_trigrams']['status'])})")
    refs.record(rules["mutual_trigrams"])
    if len(moving) != 1:
        rows += _kv("Body/use 體用", f"N/A — {len(moving)} moving lines; defined only for exactly one moving line")
    else:
        position = moving[0]
        lower, upper = trigrams[tuple(lines[:3])], trigrams[tuple(lines[3:])]
        body_is_upper = position <= 3  # 動者為用: the half without the moving line is 體
        body, use = (upper, lower) if body_is_upper else (lower, upper)
        body_mutual, use_mutual = (upper_mutual, lower_mutual) if body_is_upper else (lower_mutual, upper_mutual)
        result = trigrams[tuple(changed[:3])] if position <= 3 else trigrams[tuple(changed[3:])]
        a, b = body["element"], use["element"]
        relation = ("same" if a == b else "body_overcomes_use" if (a, b) in overcomes else
                    "use_overcomes_body" if (b, a) in overcomes else
                    "body_generates_use" if (a, b) in generates else "use_generates_body")
        row = relations[relation]
        rows += _kv("Body 體", f"{name(body)} ({'upper' if body_is_upper else 'lower'} trigram; no moving line)"
                               f" · {_status(rules['body_use']['status'])}")
        rows += _kv("Use 用", f"{name(use)} ({'lower' if body_is_upper else 'upper'} trigram; moving line {position})")
        rows += _kv("體互 / 用互", f"{name(body_mutual)} / {name(use_mutual)}")
        rows += _kv("Changed 變", name(result))
        rows += _kv("Relation", f"{row['label']} — source phrase 「{row['source_text']}」")
        for rid in ("body_use", "body_use_roles", "body_use_mutual", "body_use_relations"):
            refs.record(rules[rid])
        refs.record(data["element_relations"])
        refs.record(row)
        if h["primary"]["number"] in (1, 2):
            alt = rules["mutual_qian_kun_relating"]
            relating_upper, relating_lower = mutual(changed)
            rows += _kv("Alternative", f"乾坤無互，互其變卦 → 上互 {name(relating_upper)} · 下互 {name(relating_lower)}"
                                       " (priority unknown; not combined with 體互/用互)")
            refs.record(alt)
    rows += _kv("Season 旺衰", "not evaluated — no sourced month-to-season mapping")
    footer.append(("Meihua / 梅花易數", refs, refs))
    return rows


# ---------------------------------------------------------------------------
# 納甲: static chart, changed lines in the primary-palace frame, day/month membership
# ---------------------------------------------------------------------------

def _pillar(value):
    """Return the sexagenary index of a stored pillar, or None if absent or invalid."""
    if not isinstance(value, str) or len(value) != 2 or value[0] not in STEMS or value[1] not in BRANCHES:
        return None
    stem, branch = STEMS.index(value[0]), BRANCHES.index(value[1])
    if stem % 2 != branch % 2:
        return None
    return next(i for i in range(60) if i % 10 == stem and i % 12 == branch)


def _najia_rows(record, h, footer):
    data, sources = _load("najia", "0.3.0")
    refs = _Refs(sources, data["passages"])
    profile = data["profiles"][0]
    rules = {r["id"]: r for r in profile["rules"]}
    tables = profile["tables"]
    charts = {c["number"]: c for c in profile["hexagrams"]}
    palaces = {p["id"]: p for p in profile["palaces"]}
    primary, relating = charts[h["primary"]["number"]], charts[h["relating"]["number"]]
    palace = palaces[primary["palace_id"]]
    values, moving = h["lines_bottom_to_top"], h["moving_lines"]
    generates = {(e["from"], e["to"]) for e in tables["element_relations"]["generates"]}
    overcomes = {(e["from"], e["to"]) for e in tables["element_relations"]["overcomes"]}

    def inherited(chart, line=None):
        """Nearest source_refs: line, then hexagram, then profile; an explicit [] blocks."""
        for item in (line, chart, profile):
            if item is not None and "source_refs" in item:
                return item["source_refs"]
        return []

    branch_rows = {r["branch"]: r for r in tables["branch_elements"]}
    relation_rows = {r["relation_to_palace"]: r for r in tables["six_relatives"]}
    najia_rows = tables["trigram_najia"]

    def line_evidence(chart, line, relation):
        """Record the refs and table rows behind one displayed line."""
        refs.add(inherited(chart, line))
        refs.record(branch_rows[line["branch"]])
        refs.record(relation_rows[relation])

    def half_evidence(chart):
        """Record the 納甲 rows that give the stems and branches of both trigram halves."""
        for half, part in (("inner", chart["lines"][:3]), ("outer", chart["lines"][3:])):
            branches = [line["branch"] for line in part]
            refs.record(next(r for r in najia_rows if r["half"] == half and r["stem"] == part[0]["stem"]
                             and r["branches"] == branches))

    def relation_to_palace(element):
        p = palace["element"]
        return ("same" if element == p else "generates_palace" if (element, p) in generates else
                "overcomes_palace" if (element, p) in overcomes else
                "generated_by_palace" if (p, element) in generates else "overcome_by_palace")

    refs.add(inherited(primary))  # palace, stage and 世/應 of the primary chart
    refs.record(palace)
    refs.record(rules["shi_ying"])
    half_evidence(primary)

    # Time context: stored pillars only, never recomputed. Human View has already
    # required any timestamp to carry the UTC+08:00 reference offset.
    pillars = record.get("ganzhi") if isinstance(record.get("ganzhi"), dict) else {}
    day, month = _pillar(pillars.get("day")), _pillar(pillars.get("month"))
    stamp = record.get("timestamp")
    late_zi = isinstance(stamp, str) and datetime.fromisoformat(stamp.replace("Z", "+00:00")).hour == 23

    def pillar_state(key, index):
        value = pillars.get(key)
        if index is not None:
            return value
        return "absent" if value is None else f"invalid ({value!r})"
    spirits = void = broken = None
    if day is not None:
        order = tables["six_spirits"]["order"]
        start = next(s["spirit"] for s in tables["six_spirits"]["starts"] if s["day_stem"] == STEMS[day % 10])
        spirits = [order[(order.index(start) + i) % 6] for i in range(6)]
        head = STEMS[(day - day % 10) % 10] + BRANCHES[(day - day % 10) % 12]
        void = next(r["void_branches"] for r in tables["xunkong"] if r["xun_head"] == head)
        for rid in ("six_spirits_day", "xunkong_day"):
            refs.record(rules[rid])
        refs.record(tables["six_spirits"])
        refs.record(next(s for s in tables["six_spirits"]["starts"] if s["day_stem"] == STEMS[day % 10]))
        refs.record(next(r for r in tables["xunkong"] if r["xun_head"] == head))
    if month is not None:
        clash = next(r for r in tables["branch_relations"]
                     if r["kind"] == "six_clash" and BRANCHES[month % 12] in r["branches"])
        broken = next(b for b in clash["branches"] if b != BRANCHES[month % 12]) if len(set(clash["branches"])) == 2 else None
        refs.record(rules["yuepo"])
        refs.record(clash)

    def flags(branch):
        return [m for m, hit in (("旬空", void and branch in void), ("月破", broken == branch)) if hit]

    table = []
    for line in reversed(primary["lines"]):
        p = line["position"]
        line_evidence(primary, line, relation_to_palace(line["element"]))
        mark = "世" if p == primary["shi_position"] else "應" if p == primary["ying_position"] else ""
        spirit = _SPIRIT[spirits[p - 1]] if spirits else "—"
        marks = flags(line["branch"])
        move = changed_text = turn = ""
        if p in moving:
            changed = relating["lines"][p - 1]
            move = "○" if values[p - 1] == 9 else "×"
            a, b = changed["element"], line["element"]
            turn = "回頭生" if (a, b) in generates else "回頭剋" if (a, b) in overcomes else "—"
            relation = relation_to_palace(changed["element"])
            line_evidence(relating, changed, relation)
            changed_text = (f"{_RELATIVE[relation_rows[relation]['relative']]} "
                            f"{changed['stem']}{changed['branch']}{_ELEMENT[changed['element']]}")
            marks += [f"變{m}" for m in flags(changed["branch"])]
        table.append([str(p), spirit, _RELATIVE[line["relative"]],
                      f"{line['stem']}{line['branch']}{_ELEMENT[line['element']]}", mark, move,
                      changed_text, turn, "・".join(marks)])

    rows = ["", "Najia / 納甲"]
    rows += _kv("Profile", profile["name"])
    rows += _kv("Chart", f"{h['primary']['name']} — {_PALACE[palace['id']]}宮 {_STAGE[primary['palace_stage']]}"
                         f" ({_ELEMENT[palace['element']]}) · 世{primary['shi_position']} 應{primary['ying_position']}")
    rows += _kv("旬空 Void", "".join(void) + f" (day {pillars['day']})" if void else
                f"unavailable — day pillar {pillar_state('day', day)}")
    rows += _kv("月破 Break", f"{broken} (month {pillars['month']})" if broken else
                f"unavailable — month pillar {pillar_state('month', month)}")
    rows += [""] + _table(["爻", "六神", "六親", "干支五行", "世應", "動", "變爻", "回頭", "旬空/月破"], table)
    rows.append("")
    if moving:
        for rid in ("transformed_line_relative", "huitou_sheng_ke"):
            refs.record(rules[rid])
        refs.record(tables["element_relations"])
        half_evidence(relating)
        rows += _kv("Notation", "動: ○ old yang (9) · × old yin (6). 變爻 uses the primary palace's relatives;"
                                " 回頭 is the changed line acting on the same position.")
        if primary["palace_stage"] == "pure" and relating["palace_stage"] == "pure":
            changed_palace = palaces[relating["palace_id"]]
            if (changed_palace["element"], palace["element"]) in overcomes:
                rows += _kv("卦之回頭克", f"{h['primary']['name']}→{h['relating']['name']} (pure-hexagram scope)")
                refs.record(rules["huitou_trigram"])
    rows += _kv("Membership", "旬空/月破 (變 = changed line) mark branch membership only; effect not assessed.")
    for i, candidate in enumerate(primary["hidden_candidates"]):
        rows += _kv("伏神" if i == 0 else "",
                    f"structural candidate {_RELATIVE[candidate['relative']]} "
                    f"{candidate['stem']}{candidate['branch']}{_ELEMENT[candidate['element']]} under line "
                    f"{candidate['position']} (palace head, line {candidate['head_line_position']})")
        refs.record(candidate)
    if primary["hidden_candidates"]:
        refs.record(rules["hidden_candidate"])
    context = [f"Day {pillar_state('day', day)} · month {pillar_state('month', month)}"
               " — as stored in the record, not recomputed."]
    if day is not None or month is not None:
        context.append("Project convention: solar 節 months, 00:00 day rollover; external records"
                       " unchecked; source day boundary unknown.")
    if day is None or month is None:
        context.append("Fields needing a missing or invalid pillar are omitted"
                       + (" (六神 shown as —)." if day is None else "."))
    if not isinstance(stamp, str):
        context.append("Cast time unknown: late-Zi (23:00–23:59) ambiguity cannot be excluded.")
    elif late_zi and day is not None:
        context.append("Late Zi (23:00–23:59): day-dependent fields are ambiguous.")
    for i, text in enumerate(context):
        rows += _kv("Context" if i == 0 else "", text)
    rows += _kv("Not provided", "用神, strength, 六合, general line interactions, verdicts")
    footer.append(("Najia / 納甲", refs, refs))
    return rows


def reference_rows(record, *, text_shown, include=None, details=False):
    """Return (reference rows, source rows) for a validated formed record.

    ``include`` selects sections ("bianzhan", "meihua", "najia"; default all),
    always shown in that order. Human View prints the reference rows after
    Classical Text and the source rows after Casting Record. Detailed provenance
    is added only when ``details`` is set; the summary is always shown.
    """
    include = {"bianzhan", "meihua", "najia"} if include is None else set(include)
    if not include or include - {"bianzhan", "meihua", "najia"}:
        raise ValueError("Unsupported tradition selection")
    h = record["hexagram"]
    footer = []
    rows = ["", "Interpretation References / 解卦參考", "Reference information, not interpretation."]
    if include & {"bianzhan", "meihua"}:  # the sections that display a status
        rows.append("source-verified: checked against the cited sources, not a claim of divinatory efficacy.")
    if "bianzhan" in include:
        rows.extend(_bianzhan_rows(h, text_shown, footer))
    if "meihua" in include:
        rows.extend(_meihua_rows(h, footer))
    if "najia" in include:
        rows.extend(_najia_rows(record, h, footer))
    sources = ["", "Sources / 文獻來源"]
    width = max(_width(title) for title, _, _ in footer)
    for title, summary, _ in footer:
        sources += _kv(title, summary if isinstance(summary, str) else summary.summary(ids=details), width=width)
    if details:
        sources += ["", "Detailed provenance / 出處明細"]
        for title, _, refs in footer:
            if refs is not None:
                sources.append(f"  {title}")
                sources.extend(refs.detail())
    return rows, sources

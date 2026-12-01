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

    def rows(self, title):
        rows = []
        pad = " " * (_width(title) + 4)
        for source_id, locators in self.items.items():
            rows.extend(_block(f"  {title}: " if not rows else pad, f"{source_id} — " + "; ".join(locators)))
        if self.used:
            notes = []
            for pid in self.used:
                passage, tags = self.passages[pid], []
                if any("Normalized transcription" in n for n in passage.get("notes", [])):
                    tags.append("normalized transcription")
                if passage.get("variants"):
                    tags.append(f"{len(passage['variants'])} variant(s)")
                notes.append(pid + (f" ({', '.join(tags)})" if tags else ""))
            rows.extend(_block(pad + "passages: ", "; ".join(notes)))
        return rows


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

    rows = ["", f"{convention['name']} — one convention · rule {rule['id']} (K={len(moving)}) [{rule['status']}]"]
    figures, wenyan = [], False
    for selector in rule["selectors"]:
        number = numbers[selector["figure"]]
        entry = corpus["hexagrams"][number - 1]
        prefix = f"  {_FIGURE[selector['figure']]} {number:02d} {entry['name']}"
        figures.append(number)
        wenyan = wenyan or number in (1, 2)
        kind = selector["text_kind"]
        if kind == "judgment":
            rows.append(prefix + " 卦辭" + (" (shown above)" if ("judgment", number, None) in shown else ""))
            if ("judgment", number, None) not in shown:
                rows.extend(_block("    ", entry["judgment"]))
            rows.extend(_block("    彖：", entry["tuan"]))
            rows.extend(_block("    象：", entry["image"]))
        elif kind == "special_line":
            special = entry["special_line"]
            if special is None:
                raise ValueError("Selected special line is missing")
            rows.append(f"{prefix} {special['label']}" + (" (shown above)" if ("special", number, None) in shown else ""))
            if ("special", number, None) not in shown:
                rows.extend(_block("    ", special["text"]))
                rows.extend("  " + r for r in _variant_rows(special))
            rows.extend(_block("    象：", special["image"]))
        elif kind == "line":
            positions = (moving if selector["lines"]["kind"] == "moving"
                         else [p for p in range(1, 7) if p not in moving])
            rows.append(prefix + " " + "、".join(entry["lines"][p - 1]["label"] for p in positions))
            for p in positions:
                line = entry["lines"][p - 1]
                if line["position"] != p:
                    raise ValueError("Classical line position mismatch")
                if ("line", number, p) in shown:
                    rows.append(f"    {line['label']} (shown above)")
                else:
                    rows.extend(_block(f"    {line['label']}：", line["text"]))
                    rows.extend("  " + r for r in _variant_rows(line))
                rows.extend(_block("      象：", entry["line_images"][p - 1]))
        else:
            raise ValueError("Unsupported Bianzhan selector")
    priority = rule["priority"]
    if priority["mode"] == "line_position":
        rows.append(f"  Priority: {'lower' if priority['direction'] == 'lower' else 'upper'} selected line leads")
    elif priority["mode"] == "unknown":
        rows.append("  Priority: unknown in the source (not equal weight)")
    for note in rule.get("limitations", []):
        rows.extend(_block("  Note: ", note))
    if wenyan:
        for number in dict.fromkeys(n for n in figures if n in (1, 2)):
            rows.append(f"  文言 (not shown): {pages[number - 1]['url']}")
    footer.append(("周易", [f"Chinese Wikisource {corpus['hexagrams'][n - 1]['name']} oldid {pages[n - 1]['revision']}"
                           for n in dict.fromkeys(figures)]))
    footer.append(("考變占", refs))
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
    rows = ["", f"{convention['name']}",
            f"  互卦 (all K): 上互 {name(upper_mutual)}  下互 {name(lower_mutual)}"
            f"  [{rules['mutual_trigrams']['status']}]"]
    refs.record(rules["mutual_trigrams"])
    if len(moving) != 1:
        rows.append(f"  體用: not applicable (K={len(moving)}; encoded only for exactly one moving line)")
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
        rows.append(f"  體 {name(body)}  用 {name(use)}  ({'upper' if body_is_upper else 'lower'} trigram is 體)"
                    f"  [{rules['body_use']['status']}]")
        rows.append(f"  體互 {name(body_mutual)}  用互 {name(use_mutual)}  變 {name(result)}")
        rows.append(f"  {row['label']} — source phrase: 「{row['source_text']}」")
        for rid in ("body_use", "body_use_roles", "body_use_mutual", "body_use_relations"):
            refs.record(rules[rid])
        refs.record(data["element_relations"])
        refs.record(row)
        if h["primary"]["number"] in (1, 2):
            alt = rules["mutual_qian_kun_relating"]
            relating_upper, relating_lower = mutual(changed)
            rows.append(f"  Alternative (乾坤無互，互其變卦; priority unknown, not combined with 體互/用互):"
                        f" 上互 {name(relating_upper)}  下互 {name(relating_lower)}")
            refs.record(alt)
    rows.append("  Seasonal 旺/衰 not applied (no sourced month-to-season mapping).")
    footer.append(("梅花易數", refs))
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
        marks = [m for m, hit in (("旬空", void and branch in void), ("月破", broken == branch)) if hit]
        return marks

    title = profile["name"]
    rows = ["", title,
            f"  {h['primary']['name']} — {_PALACE[palace['id']]}宮 {_STAGE[primary['palace_stage']]}"
            f" ({_ELEMENT[palace['element']]}) · 世{primary['shi_position']} 應{primary['ying_position']}"]
    for line in reversed(primary["lines"]):
        p = line["position"]
        line_evidence(primary, line, relation_to_palace(line["element"]))
        mark = "世" if p == primary["shi_position"] else "應" if p == primary["ying_position"] else "  "
        spirit = _SPIRIT[spirits[p - 1]] if spirits else "--  "
        row = f"  {p} {spirit} {_RELATIVE[line['relative']]} {line['stem']}{line['branch']}{_ELEMENT[line['element']]} {mark}"
        marks = flags(line["branch"])
        if p in moving:
            changed = relating["lines"][p - 1]
            symbol = "○" if values[p - 1] == 9 else "×"
            a, b = changed["element"], line["element"]
            turn = "回頭生" if (a, b) in generates else "回頭剋" if (a, b) in overcomes else "—"
            relation = relation_to_palace(changed["element"])
            line_evidence(relating, changed, relation)
            row += (f" {symbol}→ {_RELATIVE[relation_rows[relation]['relative']]} "
                    f"{changed['stem']}{changed['branch']}{_ELEMENT[changed['element']]} {turn}")
            changed_marks = flags(changed["branch"])
            if changed_marks:
                marks.append(f"changed {changed['branch']} in {'・'.join(changed_marks)}")
        if marks:
            row += "  [" + "・".join(marks) + "]"
        rows.append(row.rstrip())
    if moving:
        for rid in ("transformed_line_relative", "huitou_sheng_ke"):
            refs.record(rules[rid])
        refs.record(tables["element_relations"])
        half_evidence(relating)
        rows.append("  ○ old yang (9)  × old yin (6); changed lines use the primary palace's relatives.")
        if primary["palace_stage"] == "pure" and relating["palace_stage"] == "pure":
            changed_palace = palaces[relating["palace_id"]]
            if (changed_palace["element"], palace["element"]) in overcomes:
                rows.append(f"  卦之回頭克 (pure-hexagram scope): {h['primary']['name']}→{h['relating']['name']}")
                refs.record(rules["huitou_trigram"])
    for candidate in primary["hidden_candidates"]:
        rows.append(f"  Structural candidate (伏神): {_RELATIVE[candidate['relative']]} "
                    f"{candidate['stem']}{candidate['branch']}{_ELEMENT[candidate['element']]} under line "
                    f"{candidate['position']} (palace head, line {candidate['head_line_position']})")
        refs.record(candidate)
    if primary["hidden_candidates"]:
        refs.record(rules["hidden_candidate"])
    def state(key, index):
        value = pillars.get(key)
        if index is not None:
            return value
        return "absent" if value is None else f"invalid ({value!r})"

    rows.append(f"  Day {state('day', day)} · month {state('month', month)} — as stored in the record,"
                " not recomputed.")
    if day is not None or month is not None:
        rows.append("  Read under the project convention (solar 節 months, 00:00 day rollover);"
                    " not verified for externally supplied records. Source day boundary unknown.")
    if day is None or month is None:
        rows.append("  Fields that need a missing or invalid pillar are omitted.")
    if not isinstance(stamp, str):
        rows.append("  Cast time unknown: late-Zi (23:00–23:59) ambiguity cannot be excluded.")
    elif late_zi and day is not None:
        rows.append("  Late Zi (23:00–23:59): day-dependent fields are ambiguous.")
    rows.append("  旬空/月破 marks are membership only. Not provided: 用神, strength, 六合, general interactions, verdicts.")
    footer.append(("納甲", refs))
    return rows


def reference_rows(record, *, text_shown):
    """Return Human View rows for a validated formed record."""
    h = record["hexagram"]
    footer = []
    rows = ["", "Interpretation References / 解卦參考", "Reference information, not interpretation."]
    rows.extend(_bianzhan_rows(h, text_shown, footer))
    rows.extend(_meihua_rows(h, footer))
    rows.extend(_najia_rows(record, h, footer))
    rows.extend(["", "Sources"])
    for title, refs in footer:
        if isinstance(refs, _Refs):
            rows.extend(refs.rows(title))
        else:
            rows.extend(_block(f"  {title}: ", "; ".join(refs)))
    return rows

"""Interpretation References, derivation only: what each tradition selects for a formed cast.

Reads the published reference datasets (bianzhan, meihua, najia) and returns plain data
keyed by dataset identifiers, together with the evidence behind each derived field. It
never changes the cast record, selects a 用神, weighs strength or issues a verdict, and it
holds no display wording: ``traditions_view`` renders this data for the terminal, and any
other client can use the same data.
"""
import json

from trng_iching.display_text import DATA
from trng_iching.iching import YANG, line_bits
from trng_iching.lunisolar import BRANCHES, STEMS
from trng_iching.timeutil import parse_iso

TRADITIONS = ("bianzhan", "meihua", "najia")  # display order


def load(name, schema):
    """Return (dataset, its paired source records) after checking schema and pairing."""
    data = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
    sources = json.loads((DATA / f"{name}_sources.json").read_text(encoding="utf-8"))
    if data.get("schema_version") != schema or sources.get("dataset") != name:
        raise ValueError(f"Unsupported {name} reference data")
    return data, sources["sources"]


class Evidence:
    """Source references behind each derived field, grouped by the dataset record they came from.

    Every reference must resolve in the dataset's paired source file and every passage ID
    in its passages; otherwise derivation fails rather than citing nothing. ``topics`` maps
    a field identifier to one list of references per recorded dataset record, in the
    order recorded; ``items`` maps each cited source to its locators in first-seen order.
    """

    def __init__(self, sources, passages=()):
        self.sources = sources
        self.passages = {p["id"]: p for p in passages}
        self.items = {}
        self.topics = {}

    def add(self, refs, topic):
        group = []
        for ref in refs:
            sid = ref["source_id"]
            if sid not in self.sources:
                raise ValueError(f"Unresolved source reference {sid}")
            locators = self.items.setdefault(sid, [])
            if ref["locator"] not in locators:
                locators.append(ref["locator"])
            group.append(ref)
        self.topics.setdefault(topic, []).append(group)

    def record(self, item, topic):
        """Add the evidence of one dataset record: its source_refs and passage_ids."""
        self.add(item.get("source_refs", []), topic)
        for pid in item.get("passage_ids", []):
            if pid not in self.passages:
                raise ValueError(f"Unresolved passage {pid}")
            self.add(self.passages[pid]["source_refs"], topic)


# ---------------------------------------------------------------------------
# 變占: Zhu Xi's 考變占 rule and the Zhouyi passages it selects
# ---------------------------------------------------------------------------

def bianzhan(h):
    """Select the 考變占 rule for this cast and the passages it names.

    Line selections list positions with the leading line first where the rule states a
    priority. Evidence topic: ``rule``.
    """
    data, sources = load("bianzhan", "0.3.0")
    evidence = Evidence(sources, data.get("passages", []))
    convention = data["conventions"][0]
    moving = h["moving_lines"]
    numbers = {"primary": h["primary"]["number"], "relating": h["relating"]["number"]}

    def matches(when):
        return (when["moving_count"] == len(moving)
                and numbers["primary"] in when.get("primary_in", [numbers["primary"]])
                and numbers["primary"] not in when.get("primary_not_in", []))

    found = [rule for rule in convention["rules"] if matches(rule["when"])]
    if len(found) != 1:
        raise ValueError("Bianzhan rule selection is not unique")
    rule = found[0]
    priority = rule["priority"]
    evidence.record(convention, "rule")
    evidence.record(rule, "rule")
    selections = []
    for selector in rule["selectors"]:
        kind = selector["text_kind"]
        if kind not in ("judgment", "special_line", "line"):
            raise ValueError("Unsupported Bianzhan selector")
        item = dict(kind=kind, figure=selector["figure"], number=numbers[selector["figure"]])
        if kind == "line":
            stable = selector["lines"]["kind"] != "moving"
            positions = [p for p in range(1, 7) if p not in moving] if stable else list(moving)
            if priority["mode"] == "line_position" and priority["selector_id"] == selector["id"]:
                positions.sort(reverse=priority["direction"] == "upper")  # leading line first
            item.update(lines="stable" if stable else "moving", positions=positions)
        selections.append(item)
    return dict(convention=convention["name"], rule=rule["id"], priority=priority,
                limitations=list(rule.get("limitations", [])), selections=selections,
                evidence=evidence)


# ---------------------------------------------------------------------------
# 梅花易數: mutual trigrams for every cast; 體用 only for exactly one moving line
# ---------------------------------------------------------------------------

def meihua(h):
    """Mutual trigrams; with one moving line, 體/用, their mutual trigrams, the changed
    trigram and the 體用 relation row. Evidence topics: ``trigrams``, ``mutual_trigrams``,
    ``body_use``, ``body_use_mutual``, ``body_use_relation``, ``element_relations``,
    ``mutual_qian_kun_relating``."""
    data, sources = load("meihua", "0.3.0")
    evidence = Evidence(sources, data["passages"])
    convention = data["conventions"][0]
    rules = {r["id"]: r for r in convention["rules"]}
    trigrams = {tuple(t["lines_bottom_to_top"]): t for t in data["trigrams"]}
    relations = {r["id"]: r for r in data["tables"]["body_use_relations"]["rows"]}
    generates = {(e["from"], e["to"]) for e in data["element_relations"]["generates"]}
    overcomes = {(e["from"], e["to"]) for e in data["element_relations"]["overcomes"]}
    values = h["lines_bottom_to_top"]
    lines, changed = line_bits(values), line_bits(values, relating=True)
    moving = h["moving_lines"]

    def trigram(bits):
        t = trigrams[tuple(bits)]
        evidence.record(t, "trigrams")  # trigram line structure and element
        return dict(name=t["name"], element=t["element"])

    def mutual(bits):
        return trigram(bits[2:5]), trigram(bits[1:4])

    upper_mutual, lower_mutual = mutual(lines)
    evidence.record(rules["mutual_trigrams"], "mutual_trigrams")
    result = dict(moving_count=len(moving), mutual=dict(upper=upper_mutual, lower=lower_mutual),
                  body_use=None, qian_kun_relating_mutual=None, evidence=evidence)
    if len(moving) != 1:
        return result
    position = moving[0]
    body_is_upper = position <= 3  # 動者為用: the half without the moving line is 體
    lower_bits, upper_bits = lines[:3], lines[3:]
    body_bits, use_bits = (upper_bits, lower_bits) if body_is_upper else (lower_bits, upper_bits)
    body, use = trigrams[tuple(body_bits)], trigrams[tuple(use_bits)]
    a, b = body["element"], use["element"]
    relation = ("same" if a == b else "body_overcomes_use" if (a, b) in overcomes else
                "use_overcomes_body" if (b, a) in overcomes else
                "body_generates_use" if (a, b) in generates else "use_generates_body")
    row = relations[relation]
    body_use = dict(position=position, old_yang=values[position - 1] == 9,
                    body_half="upper" if body_is_upper else "lower")
    body_use["body"] = trigram(body_bits)
    body_use["use"] = trigram(use_bits)
    # 體互 is the mutual trigram on the 體 side (upper mutual = lines 3-5, lower = lines 2-4).
    body_use["body_mutual"] = trigram(lines[2:5] if body_is_upper else lines[1:4])
    body_use["use_mutual"] = trigram(lines[1:4] if body_is_upper else lines[2:5])
    body_use["changed"] = trigram(changed[:3] if position <= 3 else changed[3:])
    body_use["relation"] = dict(id=relation, label=row["label"], source_text=row["source_text"])
    evidence.record(rules["body_use"], "body_use")
    evidence.record(rules["body_use_roles"], "body_use")
    evidence.record(rules["body_use_mutual"], "body_use_mutual")
    evidence.record(rules["body_use_relations"], "body_use_relation")
    evidence.record(data["element_relations"], "element_relations")
    evidence.record(row, "body_use_relation")
    result["body_use"] = body_use
    if h["primary"]["number"] in (1, 2):
        relating_upper, relating_lower = mutual(changed)
        result["qian_kun_relating_mutual"] = dict(upper=relating_upper, lower=relating_lower)
        evidence.record(rules["mutual_qian_kun_relating"], "mutual_qian_kun_relating")
    return result


# ---------------------------------------------------------------------------
# 納甲: static chart, changed lines in the primary-palace frame, day/month membership
# ---------------------------------------------------------------------------

def pillar_index(value):
    """Return the sexagenary index of a stored pillar, or None if absent or invalid."""
    if not isinstance(value, str) or len(value) != 2 or value[0] not in STEMS or value[1] not in BRANCHES:
        return None
    stem, branch = STEMS.index(value[0]), BRANCHES.index(value[1])
    if stem % 2 != branch % 2:
        return None
    return next(i for i in range(60) if i % 10 == stem and i % 12 == branch)


def najia(record, h):
    """京房八宮納甲 chart from stored pillars only (never recomputed).

    ``lines`` run top to bottom. Evidence topics: ``palace_shi_ying``, ``najia``,
    ``relatives``, ``spirits``, ``xunkong``, ``yuepo``, ``changed_lines``, ``huitou``,
    ``trigram_huitou``, ``hidden``.
    """
    data, sources = load("najia", "0.3.0")
    evidence = Evidence(sources, data["passages"])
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

    def line_evidence(chart, line, relation, topic):
        """Record the refs and table rows behind one displayed line."""
        evidence.add(inherited(chart, line), topic)
        evidence.record(branch_rows[line["branch"]], "najia")
        evidence.record(relation_rows[relation], "relatives")

    def half_evidence(chart):
        """Record the 納甲 rows that give the stems and branches of both trigram halves."""
        for half, part in (("inner", chart["lines"][:3]), ("outer", chart["lines"][3:])):
            branches = [line["branch"] for line in part]
            evidence.record(next(r for r in najia_rows if r["half"] == half and r["stem"] == part[0]["stem"]
                                 and r["branches"] == branches), "najia")

    def relation_to_palace(element):
        p = palace["element"]
        return ("same" if element == p else "generates_palace" if (element, p) in generates else
                "overcomes_palace" if (element, p) in overcomes else
                "generated_by_palace" if (p, element) in generates else "overcome_by_palace")

    evidence.add(inherited(primary), "palace_shi_ying")  # palace, stage and 世/應 of the primary chart
    evidence.record(palace, "palace_shi_ying")
    evidence.record(rules["shi_ying"], "palace_shi_ying")
    half_evidence(primary)

    # Time context: stored pillars only. Human View has already required any timestamp
    # to carry the UTC+08:00 reference offset.
    pillars = record.get("ganzhi") if isinstance(record.get("ganzhi"), dict) else {}
    day, month = pillar_index(pillars.get("day")), pillar_index(pillars.get("month"))
    stamp = record.get("timestamp")

    spirits = void = broken = None
    if day is not None:
        order = tables["six_spirits"]["order"]
        start = next(s["spirit"] for s in tables["six_spirits"]["starts"] if s["day_stem"] == STEMS[day % 10])
        spirits = [order[(order.index(start) + i) % 6] for i in range(6)]
        head = STEMS[(day - day % 10) % 10] + BRANCHES[(day - day % 10) % 12]
        void = next(r["void_branches"] for r in tables["xunkong"] if r["xun_head"] == head)
        evidence.record(rules["six_spirits_day"], "spirits")
        evidence.record(tables["six_spirits"], "spirits")
        evidence.record(next(s for s in tables["six_spirits"]["starts"] if s["day_stem"] == STEMS[day % 10]), "spirits")
        evidence.record(rules["xunkong_day"], "xunkong")
        evidence.record(next(r for r in tables["xunkong"] if r["xun_head"] == head), "xunkong")
    if month is not None:
        clash = next(r for r in tables["branch_relations"]
                     if r["kind"] == "six_clash" and BRANCHES[month % 12] in r["branches"])
        broken = next(b for b in clash["branches"] if b != BRANCHES[month % 12]) if len(set(clash["branches"])) == 2 else None
        evidence.record(rules["yuepo"], "yuepo")
        evidence.record(clash, "yuepo")

    def marks(branch):
        return [m for m, hit in (("void", void and branch in void), ("month_break", broken == branch)) if hit]

    chart_lines = []
    for line in reversed(primary["lines"]):
        p = line["position"]
        line_evidence(primary, line, relation_to_palace(line["element"]), "najia")
        entry = dict(position=p, yang=values[p - 1] in YANG,
                     spirit=spirits[p - 1] if spirits else None, relative=line["relative"],
                     stem=line["stem"], branch=line["branch"], element=line["element"],
                     role="shi" if p == primary["shi_position"] else "ying" if p == primary["ying_position"] else None,
                     marks=marks(line["branch"]), moving=None, changed=None, turn=None, changed_marks=[])
        if p in moving:
            changed = relating["lines"][p - 1]
            a, b = changed["element"], line["element"]
            relation = relation_to_palace(changed["element"])
            line_evidence(relating, changed, relation, "changed_lines")
            entry.update(moving="old_yang" if values[p - 1] == 9 else "old_yin",
                         turn="sheng" if (a, b) in generates else "ke" if (a, b) in overcomes else None,
                         changed=dict(relative=relation_rows[relation]["relative"], stem=changed["stem"],
                                      branch=changed["branch"], element=changed["element"]),
                         changed_marks=marks(changed["branch"]))
        chart_lines.append(entry)
    hidden = []
    for candidate in primary["hidden_candidates"]:
        hidden.append(dict(relative=candidate["relative"], stem=candidate["stem"], branch=candidate["branch"],
                           element=candidate["element"], position=candidate["position"],
                           under_yang=values[candidate["position"] - 1] in YANG))
        evidence.record(candidate, "hidden")
    if primary["hidden_candidates"]:
        evidence.record(rules["hidden_candidate"], "hidden")
    trigram_huitou = False
    if moving:
        evidence.record(rules["transformed_line_relative"], "changed_lines")
        evidence.record(rules["huitou_sheng_ke"], "huitou")
        evidence.record(tables["element_relations"], "huitou")
        half_evidence(relating)
        if primary["palace_stage"] == "pure" and relating["palace_stage"] == "pure":
            if (palaces[relating["palace_id"]]["element"], palace["element"]) in overcomes:
                trigram_huitou = True
                evidence.record(rules["huitou_trigram"], "trigram_huitou")
    return dict(palace=dict(id=palace["id"], element=palace["element"]), stage=primary["palace_stage"],
                pillars=dict(day=dict(value=pillars.get("day"), valid=day is not None),
                             month=dict(value=pillars.get("month"), valid=month is not None)),
                time_known=isinstance(stamp, str),
                late_zi=isinstance(stamp, str) and parse_iso(stamp).hour == 23,
                void=void, month_break=broken, lines=chart_lines, hidden=hidden,
                trigram_huitou=trigram_huitou, moving=bool(moving), evidence=evidence)

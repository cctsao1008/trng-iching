"""Interpretation References: source lookups and deterministic derivations for a formed cast.

Optional Human View projection (``--traditions``). It reads the published reference
datasets and their paired source files; it never changes the cast record, selects a
用神, weighs strength or issues a verdict. Display names below are presentation labels
for dataset identifiers, not reference data. Internal identifiers (source, passage and
rule IDs) never reach the reader; they stay in the datasets and their source files.
"""
import json
import re
from datetime import datetime

from human_view import DATA, _block, _readable_url, _variant_rows, _width, line_name

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
_ELEMENT = {"wood": "木", "fire": "火", "earth": "土", "metal": "金", "water": "水"}
_RELATIVE = {"sibling": "兄弟", "offspring": "子孫", "wealth": "妻財", "officer": "官鬼", "parent": "父母"}
_SPIRIT = {"qinglong": "青龍", "zhuque": "朱雀", "gouchen": "勾陳",
           "tengshe": "螣蛇", "baihu": "白虎", "xuanwu": "玄武"}
_STAGE = {"pure": "八純", "gen1": "一世", "gen2": "二世", "gen3": "三世", "gen4": "四世",
          "gen5": "五世", "wandering": "遊魂", "returning": "歸魂"}
_PALACE = {"qian": "乾", "dui": "兌", "li": "離", "zhen": "震", "xun": "巽", "kan": "坎", "gen": "艮", "kun": "坤"}

# ---------------------------------------------------------------------------
# Citation catalog: how each source record is named for a reader
# ---------------------------------------------------------------------------

# kind: "print" = printed facsimile (pages cited); "siku"/"sbck" = Kanripo transcription of
# a named imperial edition; "text" = digital transcription, cited by section only and
# dropped when a printed witness of the same work supports the same record.
_WORKS = {
    "kr-KR1a0062-wyg": ("胡方平《易學啟蒙通釋》", "siku"),
    "kr-KR1a0117-wyg": ("《御纂周易折中》", "siku"),
    "kr-KR1a0094-wyg": ("韓邦奇《啟蒙意見》", "siku"),
    "nlc-meihua-1925-wenming": ("《梅花易數》", "print"),
    "ws-meihua": ("《梅花易數》", "text"),
    "ctext-meihua": ("《梅花易數》", "text"),
    "kr-KR3g0030-wyg": ("《京氏易傳》", "siku"),
    "kr-KR3g0030-sbck": ("《京氏易傳》", "sbck"),
    "kr-KR3g0051-wyg": ("《欽定協紀辨方書》", "siku"),
    "kr-KR3g0031-wyg": ("《六壬大全》", "siku"),
    "dzg-zengshan-buyi": ("《增刪卜易》", "text"),
    "ws-zengshan-buyi": ("《增刪卜易》", "text"),
    "nlc-zengshan-1925-wenming": ("《增刪卜易》", "print"),
    "dzg-buzhi-zhengzong": ("《卜筮正宗》", "text"),
    "ctext-buzhi-zhengzong": ("《卜筮正宗》", "text"),
}
_EDITION = {"print": "民國十四年上海文明書局本", "siku": "文淵閣四庫全書本", "sbck": "四部叢刊本"}


def _load(name, schema):
    data = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
    sources = json.loads((DATA / f"{name}_sources.json").read_text(encoding="utf-8"))
    if data.get("schema_version") != schema or sources.get("dataset") != name:
        raise ValueError(f"Unsupported {name} reference data")
    for sid, source in sources["sources"].items():
        if sid not in _WORKS or source["title"] not in _WORKS[sid][0]:
            raise ValueError(f"No reader citation for source {sid}")
    return data, sources["sources"]


def _place(ref):
    """Reader location of one reference: 卷, 〈篇〉 and printed page; None if it has none.

    Database-only details (leaf IDs, scan PDF pages, revision IDs, capture notes) are
    not shown; they remain in the dataset.
    """
    sid, locator = ref["source_id"], ref["locator"]
    location = ref.get("location") or {}
    juan = location.get("juan")
    if juan is None:
        match = re.match(r"(卷\S+?)(?:\s|$)", locator)
        juan = match.group(1) if match else None
    section = location.get("section")
    if section is None:
        match = re.search(r"〈(.+?)〉", locator)
        section = match.group(1) if match else None
    text = (juan or "") + (f"〈{section}〉" if section else "")
    if not section and sid.startswith("kr-KR3g0030"):  # 京氏易傳 structural attestations
        if "陸績注" in locator:
            text += "陸績注"
        elif any(k in locator for k in ("palace", "64/64", "八宮")):
            text += "八宮"
        else:
            raise ValueError(f"Unformatted locator {locator!r}")
    if _WORKS[sid][1] == "print":
        match = re.search(r"printed p\.(\S+)", locator)
        if not match:
            raise ValueError(f"Printed witness without a page: {locator!r}")
        text += f"頁{match.group(1)}"
    return text or None


_NUMERALS = "一二三四五六七八九十"


def _order(place):
    """Sort key: 卷 number, then printed page; places without them keep their order last."""
    juan = re.match(r"卷([一二三四五六七八九十]+)", place)
    page = re.search(r"頁(\d+)", place)
    return (_NUMERALS.index(juan.group(1)[0]) if juan else 99, int(page.group(1)) if page else 0)


def _same_section(a, b):
    """Compare section names across witnesses (章/起例/第N and 尅/剋 vary)."""
    def norm(s):
        s = re.sub(r"第[一二三四五六七八九十百]+$", "", re.sub(r"^卷\S+?〈|〈|〉|頁\S+$", "", s))
        return s.replace("章", "").replace("起例", "").replace("尅", "克").replace("剋", "克")
    a, b = norm(a), norm(b)
    return bool(a) and bool(b) and (a in b or b in a)


class _Refs:
    """Collect the source references and passages behind each displayed field.

    Each reference must resolve in the dataset's paired source file and each passage ID
    in the dataset's passages; otherwise rendering fails rather than citing nothing.
    ``topic`` names the displayed field the evidence supports.
    """

    def __init__(self, sources, passages=()):
        self.sources, self.items = sources, {}
        self.passages = {p["id"]: p for p in passages}
        self.cites = {}  # topic -> [(source_id, place)]

    def add(self, refs, topic):
        cites = self.cites.setdefault(topic, [])
        printed = {_WORKS[r["source_id"]][0] for r in refs
                   if r["source_id"] in _WORKS and _WORKS[r["source_id"]][1] == "print"}
        for ref in refs:
            sid = ref["source_id"]
            if sid not in self.sources:
                raise ValueError(f"Unresolved source reference {sid}")
            locators = self.items.setdefault(sid, [])
            if ref["locator"] not in locators:
                locators.append(ref["locator"])
            work, kind = _WORKS[sid]
            if kind == "text" and work in printed:
                continue  # the printed witness of this record is cited instead
            entry = (sid, _place(ref))
            if entry not in cites:
                cites.append(entry)

    def record(self, item, topic):
        """Add the evidence of one dataset record: its source_refs and passage_ids."""
        self.add(item.get("source_refs", []), topic)
        for pid in item.get("passage_ids", []):
            if pid not in self.passages:
                raise ValueError(f"Unresolved passage {pid}")
            self.add(self.passages[pid]["source_refs"], topic)

    def works(self, primary=None):
        """Titles of the works cited, the tradition's main work first."""
        titles = list(dict.fromkeys(_WORKS[sid][0] for sid in self.items))
        return sorted(titles, key=lambda t: t != primary)

    def detail(self, primary=None, order=()):
        """One row per work under each field, as reader citations; fields in ``order`` first."""
        rows, width = [], max((_width(t) for t in self.cites), default=0)
        topics = sorted(self.cites, key=lambda t: order.index(t) if t in order else len(order))
        for topic in topics:
            cites = self.cites[topic]
            by_work = {}
            for sid, place in cites:
                work, kind = _WORKS[sid]
                key = (work, "print" if kind in ("print", "text") else kind)
                places = by_work.setdefault(key, [])
                if place and all(p != place for _, p in places):
                    places.append((kind, place))
            lines = []
            for (work, kind), places in sorted(by_work.items(), key=lambda item: item[0][0] != primary):
                printed = [p for k, p in places if k == "print"]
                shown = [p for k, p in places if k != "text" or not any(_same_section(p, q) for q in printed)]
                # A place covered by a fuller one (頁5 by 頁5–6, 八宮 by 卷上–卷下八宮) is dropped.
                shown = [p for p in shown if not any(q != p and (q.startswith(p + "–") or q.endswith(p))
                                                     for q in shown)]
                shown.sort(key=_order)
                text = "、".join(shown)
                if work != primary:
                    text = work + text
                if kind in ("siku", "sbck"):
                    text += f"（{_EDITION[kind]}）"
                if text:
                    lines.append(text)
            for i, text in enumerate(lines):
                label = topic if i == 0 else ""
                rows.append("    " + label + " " * (width - _width(label)) + "  " + text)
        return rows


def _kv(label, value, indent=2, width=0):
    """One "label：value" row; continuation rows align under the value."""
    head = " " * indent + label + " " * max(width - _width(label), 0)
    return _block(head + "：", value)


def _table(header, body):
    """Fixed columns measured in terminal display width (East Asian wide = 2)."""
    widths = [max(_width(row[i]) for row in [header, *body]) for i in range(len(header))]
    return [("  " + "  ".join(c + " " * (widths[i] - _width(c)) for i, c in enumerate(row))).rstrip()
            for row in [header, *body]]


def _bits(values, *, relating=False):
    return [1 if v in ((7, 6) if relating else (7, 9)) else 0 for v in values]


# ---------------------------------------------------------------------------
# Zhouyi passages selected under Zhu Xi's 考變占
# ---------------------------------------------------------------------------

# Reader wording of each rule, following 朱熹's own sentence for that case.
_RULES = {
    "k0": ("六爻不變", "占本卦卦辭，以內卦為貞、外卦為悔"),
    "k1": ("一爻變", "以本卦變爻辭占"),
    "k2": ("二爻變", "以本卦二變爻辭占，以上爻為主"),
    "k3": ("三爻變", "占本卦及之卦卦辭，本卦為貞、之卦為悔；孰為主依朱熹卦變圖次序而定，尚未核實"),
    "k4": ("四爻變", "以之卦二不變爻占，以下爻為主"),
    "k5": ("五爻變", "以之卦不變爻占"),
    "k6_qian_kun": ("六爻皆變", "乾坤占二用"),
    "k6_other": ("六爻皆變", "占之卦卦辭"),
}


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
    if rule["id"] not in _RULES:
        raise ValueError(f"No reader wording for Bianzhan rule {rule['id']}")
    label, method = _RULES[rule["id"]]
    priority = rule["priority"]
    if priority["mode"] == "line_position" and f"以{'上' if priority['direction'] == 'upper' else '下'}爻為主" not in method:
        raise ValueError("Bianzhan priority wording does not match the dataset")
    refs.record(convention, label)
    refs.record(rule, label)

    # Passages already printed by Classical Text / 周易 (--text).
    shown = set()
    if text_shown:
        shown.add(("judgment", numbers["primary"], None))
        shown.update(("line", numbers["primary"], p) for p in moving)
        if numbers["relating"] != numbers["primary"]:
            shown.add(("judgment", numbers["relating"], None))
        if len(moving) == 6:
            shown.add(("special", numbers["primary"], None))

    targets, seen_all, texts, figures = [], True, [], []
    for selector in rule["selectors"]:
        number = numbers[selector["figure"]]
        entry = corpus["hexagrams"][number - 1]
        figures.append(number)
        kind = selector["text_kind"]
        # A passage Classical Text already prints, with its commentary, is named only;
        # everything else is printed in full with its commentary.
        if kind == "judgment":
            seen = ("judgment", number, None) in shown
            targets.append(f"{entry['name']} 卦辭")
            if not seen:
                texts.extend(_block(f"  {entry['name']} 卦辭：", entry["judgment"]))
                texts.extend(_block("      彖：", entry["tuan"]))
                texts.extend(_block("      象：", entry["image"]))
        elif kind == "special_line":
            special = entry["special_line"]
            if special is None:
                raise ValueError("Selected special line is missing")
            seen = ("special", number, None) in shown
            targets.append(f"{entry['name']} {special['label']}")
            if not seen:
                texts.extend(_block(f"  {entry['name']} {special['label']}：", special["text"]))
                texts.extend("    " + r for r in _variant_rows(special))
                texts.extend(_block("      象：", special["image"]))
        elif kind == "line":
            stable = selector["lines"]["kind"] != "moving"
            positions = [p for p in range(1, 7) if p not in moving] if stable else list(moving)
            if priority["mode"] == "line_position" and priority["selector_id"] == selector["id"]:
                positions.sort(reverse=priority["direction"] == "upper")  # leading line first
            seen = all(("line", number, p) in shown for p in positions)
            targets.append(f"{entry['name']} " + "、".join(entry["lines"][p - 1]["label"] for p in positions))
            for p in sorted(positions):
                line = entry["lines"][p - 1]
                if line["position"] != p:
                    raise ValueError("Classical line position mismatch")
                if ("line", number, p) in shown:
                    continue
                texts.extend(_block(f"  {entry['name']} {line['label']}：", line["text"]))
                texts.extend("    " + r for r in _variant_rows(line))
                texts.extend(_block("      象：", entry["line_images"][p - 1]))
        else:
            raise ValueError("Unsupported Bianzhan selector")
        seen_all = seen_all and seen
    caveat = "（朱熹自言：經傳無文，以例推之）" if any("經傳無文" in n for n in rule.get("limitations", [])) else ""
    rows = ["", f"變占（{convention['name']}）"]
    rows += _block(f"  {label}：", f"{method} → {'；'.join(targets)}" + ("（見經文）" if seen_all else "") + caveat)
    for number in dict.fromkeys(n for n in figures if n in (1, 2)):
        rows += _block("  〈文言〉未列出：", _readable_url(pages[number - 1]["url"]))
    if texts:
        rows += [""] + texts
    footer.append(("周易", "維基文庫《周易》", None, None, ()))
    footer.append(("變占", convention["name"], refs, None, ()))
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
        refs.record(t, "八卦五行")  # trigram line structure and element
        return f"{t['name']}{_ELEMENT[t['element']]}"

    def mutual(bits):
        return trigrams[tuple(bits[2:5])], trigrams[tuple(bits[1:4])]

    upper_mutual, lower_mutual = mutual(lines)
    rows = ["", "梅花易數"]
    body_rows = [("互卦", f"上互 {name(upper_mutual)} · 下互 {name(lower_mutual)}")]
    refs.record(rules["mutual_trigrams"], "互卦")
    if len(moving) != 1:
        body_rows.append(("體用", "一爻動時方論體用（" + (f"本卦{'一二三四五六'[len(moving) - 1]}爻動" if moving else "本卦無動爻") + "）"))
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
        moving_name = line_name(position, values[position - 1] == 9)
        body_rows += [("體", f"{name(body)}（{'上' if body_is_upper else '下'}卦）"),
                      ("用", f"{name(use)}（{'下' if body_is_upper else '上'}卦，{moving_name}動）"),
                      ("體互／用互", f"{name(body_mutual)}／{name(use_mutual)}"),
                      ("變卦", name(result)),
                      ("體用", f"{row['label']} ——「{row['source_text']}」")]
        refs.record(rules["body_use"], "體用")
        refs.record(rules["body_use_roles"], "體用")
        refs.record(rules["body_use_mutual"], "體互用互")
        refs.record(rules["body_use_relations"], row["label"])
        refs.record(data["element_relations"], "五行生剋")
        refs.record(row, row["label"])
        if h["primary"]["number"] in (1, 2):
            relating_upper, relating_lower = mutual(changed)
            body_rows.append(("另法", f"乾坤無互，互其變卦 → 上互 {name(relating_upper)} · 下互 {name(relating_lower)}"
                                      "（與體互、用互孰先，原書未明）"))
            refs.record(rules["mutual_qian_kun_relating"], "乾坤互變卦")
    width = max(_width(k) for k, _ in body_rows)
    for key, value in body_rows:
        rows += _kv(key, value, width=width)
    footer.append(("梅花易數", None, refs, "《梅花易數》", ()))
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

    def line_evidence(chart, line, relation, topic):
        """Record the refs and table rows behind one displayed line."""
        refs.add(inherited(chart, line), topic)
        refs.record(branch_rows[line["branch"]], "納甲干支")
        refs.record(relation_rows[relation], "六親")

    def half_evidence(chart):
        """Record the 納甲 rows that give the stems and branches of both trigram halves."""
        for half, part in (("inner", chart["lines"][:3]), ("outer", chart["lines"][3:])):
            branches = [line["branch"] for line in part]
            refs.record(next(r for r in najia_rows if r["half"] == half and r["stem"] == part[0]["stem"]
                             and r["branches"] == branches), "納甲干支")

    def relation_to_palace(element):
        p = palace["element"]
        return ("same" if element == p else "generates_palace" if (element, p) in generates else
                "overcomes_palace" if (element, p) in overcomes else
                "generated_by_palace" if (p, element) in generates else "overcome_by_palace")

    refs.add(inherited(primary), "卦宮世應")  # palace, stage and 世/應 of the primary chart
    refs.record(palace, "卦宮世應")
    refs.record(rules["shi_ying"], "卦宮世應")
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
        refs.record(rules["six_spirits_day"], "六神")
        refs.record(tables["six_spirits"], "六神")
        refs.record(next(s for s in tables["six_spirits"]["starts"] if s["day_stem"] == STEMS[day % 10]), "六神")
        refs.record(rules["xunkong_day"], "旬空")
        refs.record(next(r for r in tables["xunkong"] if r["xun_head"] == head), "旬空")
    if month is not None:
        clash = next(r for r in tables["branch_relations"]
                     if r["kind"] == "six_clash" and BRANCHES[month % 12] in r["branches"])
        broken = next(b for b in clash["branches"] if b != BRANCHES[month % 12]) if len(set(clash["branches"])) == 2 else None
        refs.record(rules["yuepo"], "月破")
        refs.record(clash, "月破")

    def flags(branch):
        return [m for m, hit in (("旬空", void and branch in void), ("月破", broken == branch)) if hit]

    table = []
    for line in reversed(primary["lines"]):
        p = line["position"]
        line_evidence(primary, line, relation_to_palace(line["element"]), "納甲干支")
        mark = "世" if p == primary["shi_position"] else "應" if p == primary["ying_position"] else ""
        spirit = _SPIRIT[spirits[p - 1]] if spirits else "—"
        marks = flags(line["branch"])
        move = changed_text = turn = ""
        if p in moving:
            changed = relating["lines"][p - 1]
            move = "○" if values[p - 1] == 9 else "×"
            a, b = changed["element"], line["element"]
            turn = "回頭生" if (a, b) in generates else "回頭剋" if (a, b) in overcomes else ""
            relation = relation_to_palace(changed["element"])
            line_evidence(relating, changed, relation, "變爻")
            changed_text = (f"{_RELATIVE[relation_rows[relation]['relative']]} "
                            f"{changed['stem']}{changed['branch']}{_ELEMENT[changed['element']]}")
            marks += [f"變{m}" for m in flags(changed["branch"])]
        table.append([line_name(p, values[p - 1] in (7, 9)), spirit, _RELATIVE[line["relative"]],
                      f"{line['stem']}{line['branch']}{_ELEMENT[line['element']]}", mark, move,
                      changed_text, turn, "・".join(marks)])

    def pillar_text(key, index, unit):
        value = pillars.get(key)
        if index is not None:
            return f"{value}{unit}"
        return f"{unit}柱不明" if value is None else f"{unit}柱無效（{value}）"

    context = [pillar_text("day", day, "日") + ("" if day is not None else "（六神、旬空從略）"),
               pillar_text("month", month, "月") + ("" if month is not None else "（月破從略）")]
    if void:
        context.append("旬空 " + "".join(void))
    if broken:
        context.append(f"月破 {broken}")
    rows = ["", "納甲（京房八宮）",
            f"  {h['primary']['name']} · {_PALACE[palace['id']]}宮{_STAGE[primary['palace_stage']]}"
            f" · 宮屬{_ELEMENT[palace['element']]}",
            "  " + " · ".join(context)]
    if day is not None and not isinstance(stamp, str):
        rows.append("  起卦時刻不明，未能排除晚子時（日柱可能屬次日）")
    elif day is not None and late_zi:
        rows.append("  晚子時（23:00–23:59）起卦：日柱有當日、次日兩說，六神、旬空隨之不同")
    rows += [""] + _table(["爻", "六神", "六親", "干支", "世應", "動", "變爻", "回頭", "空破"], table)
    notes = []
    for candidate in primary["hidden_candidates"]:
        hidden_under = line_name(candidate["position"], values[candidate["position"] - 1] in (7, 9))
        notes.append(("伏神", f"{_RELATIVE[candidate['relative']]} "
                              f"{candidate['stem']}{candidate['branch']}{_ELEMENT[candidate['element']]}，"
                              f"伏於{hidden_under}下"))
        refs.record(candidate, "伏神")
    if primary["hidden_candidates"]:
        refs.record(rules["hidden_candidate"], "伏神")
    if moving:
        refs.record(rules["transformed_line_relative"], "變爻")
        refs.record(rules["huitou_sheng_ke"], "回頭生剋")
        refs.record(tables["element_relations"], "回頭生剋")
        half_evidence(relating)
        if primary["palace_stage"] == "pure" and relating["palace_stage"] == "pure":
            changed_palace = palaces[relating["palace_id"]]
            if (changed_palace["element"], palace["element"]) in overcomes:
                notes.append(("卦之回頭克", f"{h['primary']['name']}→{h['relating']['name']}"))
                refs.record(rules["huitou_trigram"], "卦之回頭克")
    if notes:
        rows.append("")
        for key, value in notes:
            rows += _kv(key, value)
    if moving:
        rows.append("  ○ 老陽　× 老陰")
    footer.append(("納甲", None, refs, "《增刪卜易》",
                   ("卦宮世應", "納甲干支", "六親", "六神", "旬空", "月破", "變爻", "回頭生剋", "卦之回頭克", "伏神")))
    return rows


def reference_rows(record, *, text_shown, include=None, details=False):
    """Return (reference rows, source rows) for a validated formed record.

    ``include`` selects sections ("bianzhan", "meihua", "najia"; default all),
    always shown in that order. Human View prints the reference rows after
    Classical Text and the source rows after Casting Record. ``details`` adds
    reader citations (work, 卷, 篇, printed page) for each displayed field.
    """
    include = {"bianzhan", "meihua", "najia"} if include is None else set(include)
    if not include or include - {"bianzhan", "meihua", "najia"}:
        raise ValueError("Unsupported tradition selection")
    h = record["hexagram"]
    footer = []
    rows = ["", "Interpretation References / 解卦參考", "各派查表結果，不含吉凶判斷。"]
    if "bianzhan" in include:
        rows.extend(_bianzhan_rows(h, text_shown, footer))
    if "meihua" in include:
        rows.extend(_meihua_rows(h, footer))
    if "najia" in include:
        rows.extend(_najia_rows(record, h, footer))
    sources = ["", "Sources / 文獻來源"]
    width = max(_width(label) for label, *_ in footer)
    for label, title, refs, primary, _ in footer:
        sources += _kv(label, title or "、".join(refs.works(primary)), width=width)
    if details:
        sources += ["", "Detailed provenance / 出處明細"]
        for label, title, refs, primary, order in footer:
            if refs is None:
                continue
            editions = {_WORKS[sid][1] for sid, _ in sum(refs.cites.values(), []) if _WORKS[sid][0] == primary}
            heading = label + (f"（{primary}，{_EDITION['print']}）" if "print" in editions and label == "納甲"
                               else f"（{_EDITION['print']}）" if "print" in editions else "")
            sources.append(f"  {heading}")
            sources.extend(refs.detail(primary, order))
    return rows, sources

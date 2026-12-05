"""Interpretation References, terminal rendering (``--traditions``).

``traditions`` derives what each tradition selects; this module turns that data into
Human View rows and reader citations. Display names below are presentation labels for
dataset identifiers, not reference data. Internal identifiers (source, passage and rule
IDs) never reach the reader; they stay in the datasets and their source files.
"""
import json
import re

from trng_iching import traditions
from trng_iching.display_text import DATA, display_width, indented, line_name, readable_url, variant_rows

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


def _check_catalog(sources):
    """Every source in a dataset's source file must have a reader citation."""
    for sid, source in sources.items():
        if sid not in _WORKS or source["title"] not in _WORKS[sid][0]:
            raise ValueError(f"No reader citation for source {sid}")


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


class _Citations:
    """Reader citations for one tradition, rendered from its ``traditions.Evidence``.

    Within each record, a digital transcription is dropped when a printed witness of the
    same work supports that record. ``labels`` maps evidence topics to display labels.
    """

    def __init__(self, evidence, labels):
        _check_catalog(evidence.sources)
        self.items = evidence.items
        self.cites = {}  # display label -> [(source_id, place)]
        for topic, groups in evidence.topics.items():
            cites = self.cites.setdefault(labels[topic], [])
            for refs in groups:
                printed = {_WORKS[r["source_id"]][0] for r in refs if _WORKS[r["source_id"]][1] == "print"}
                for ref in refs:
                    work, kind = _WORKS[ref["source_id"]]
                    if kind == "text" and work in printed:
                        continue  # the printed witness of this record is cited instead
                    entry = (ref["source_id"], _place(ref))
                    if entry not in cites:
                        cites.append(entry)

    def works(self, primary=None):
        """Titles of the works cited, the tradition's main work first."""
        titles = list(dict.fromkeys(_WORKS[sid][0] for sid in self.items))
        return sorted(titles, key=lambda t: t != primary)

    def detail(self, primary=None, order=()):
        """One row per work under each field, as reader citations; fields in ``order`` first."""
        rows, width = [], max((display_width(t) for t in self.cites), default=0)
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
                rows.append("    " + label + " " * (width - display_width(label)) + "  " + text)
        return rows


def _kv(label, value, indent=2, width=0):
    """One "label：value" row; continuation rows align under the value."""
    head = " " * indent + label + " " * max(width - display_width(label), 0)
    return indented(head + "：", value)


def _table(header, body):
    """Fixed columns measured in terminal display width (East Asian wide = 2)."""
    widths = [max(display_width(row[i]) for row in [header, *body]) for i in range(len(header))]
    return [("  " + "  ".join(c + " " * (widths[i] - display_width(c)) for i, c in enumerate(row))).rstrip()
            for row in [header, *body]]


# ---------------------------------------------------------------------------
# 變占: Zhu Xi's 考變占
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




def _trigram(t):
    return f"{t['name']}{_ELEMENT[t['element']]}"


def _bianzhan_rows(h, text_shown, footer):
    corpus = json.loads((DATA / "zhouyi.json").read_text(encoding="utf-8"))
    pages = json.loads((DATA / "zhouyi_sources.json").read_text(encoding="utf-8"))["pages"]
    if corpus["schema_version"] != "0.1.0" or len(corpus["hexagrams"]) != 64 or len(pages) != 64:
        raise ValueError("Unsupported classical text corpus")
    numbers = {"primary": h["primary"]["number"], "relating": h["relating"]["number"]}
    for number in numbers.values():
        entry, page = corpus["hexagrams"][number - 1], pages[number - 1]
        if entry["number"] != number or page["number"] != number or entry["name"] != page["name"]:
            raise ValueError("Classical text identity mismatch")
    derived = traditions.bianzhan(h)
    if derived["rule"] not in _RULES:
        raise ValueError(f"No reader wording for Bianzhan rule {derived['rule']}")
    label, method = _RULES[derived["rule"]]
    priority = derived["priority"]
    if priority["mode"] == "line_position" and f"以{'上' if priority['direction'] == 'upper' else '下'}爻為主" not in method:
        raise ValueError("Bianzhan priority wording does not match the dataset")
    moving = h["moving_lines"]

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
    for selection in derived["selections"]:
        number = selection["number"]
        entry = corpus["hexagrams"][number - 1]
        figures.append(number)
        kind = selection["kind"]
        # A passage Classical Text already prints, with its commentary, is named only;
        # everything else is printed in full with its commentary.
        if kind == "judgment":
            seen = ("judgment", number, None) in shown
            targets.append(f"{entry['name']} 卦辭")
            if not seen:
                texts.extend(indented(f"  {entry['name']} 卦辭：", entry["judgment"]))
                texts.extend(indented("      彖：", entry["tuan"]))
                texts.extend(indented("      象：", entry["image"]))
        elif kind == "special_line":
            special = entry["special_line"]
            if special is None:
                raise ValueError("Selected special line is missing")
            seen = ("special", number, None) in shown
            targets.append(f"{entry['name']} {special['label']}")
            if not seen:
                texts.extend(indented(f"  {entry['name']} {special['label']}：", special["text"]))
                texts.extend("    " + r for r in variant_rows(special))
                texts.extend(indented("      象：", special["image"]))
        else:
            positions = selection["positions"]
            seen = all(("line", number, p) in shown for p in positions)
            targets.append(f"{entry['name']} " + "、".join(entry["lines"][p - 1]["label"] for p in positions))
            for p in sorted(positions):
                line = entry["lines"][p - 1]
                if line["position"] != p:
                    raise ValueError("Classical line position mismatch")
                if ("line", number, p) in shown:
                    continue
                texts.extend(indented(f"  {entry['name']} {line['label']}：", line["text"]))
                texts.extend("    " + r for r in variant_rows(line))
                texts.extend(indented("      象：", entry["line_images"][p - 1]))
        seen_all = seen_all and seen
    caveat = "（朱熹自言：經傳無文，以例推之）" if any("經傳無文" in n for n in derived["limitations"]) else ""
    rows = ["", f"變占（{derived['convention']}）"]
    rows += indented(f"  {label}：", f"{method} → {'；'.join(targets)}" + ("（見經文）" if seen_all else "") + caveat)
    for number in dict.fromkeys(n for n in figures if n in (1, 2)):
        rows += indented("  〈文言〉未列出：", readable_url(pages[number - 1]["url"]))
    if texts:
        rows += [""] + texts
    footer.append(("周易", "維基文庫《周易》", None, None, ()))
    footer.append(("變占", derived["convention"], _Citations(derived["evidence"], {"rule": label}), None, ()))
    return rows


# ---------------------------------------------------------------------------
# 梅花易數
# ---------------------------------------------------------------------------

def _meihua_rows(h, footer):
    derived = traditions.meihua(h)
    rows = ["", "梅花易數"]
    mutual = derived["mutual"]
    body_rows = [("互卦", f"上互 {_trigram(mutual['upper'])} · 下互 {_trigram(mutual['lower'])}")]
    body_use = derived["body_use"]
    labels = {"trigrams": "八卦五行", "mutual_trigrams": "互卦", "body_use": "體用", "body_use_mutual": "體互用互",
              "element_relations": "五行生剋", "mutual_qian_kun_relating": "乾坤互變卦"}
    if body_use is None:
        count = derived["moving_count"]
        body_rows.append(("體用", "一爻動時方論體用（" + (f"本卦{'一二三四五六'[count - 1]}爻動" if count else "本卦無動爻") + "）"))
    else:
        upper = body_use["body_half"] == "upper"
        relation = body_use["relation"]
        labels["body_use_relation"] = relation["label"]
        moving_name = line_name(body_use["position"], body_use["old_yang"])
        body_rows += [("體", f"{_trigram(body_use['body'])}（{'上' if upper else '下'}卦）"),
                      ("用", f"{_trigram(body_use['use'])}（{'下' if upper else '上'}卦，{moving_name}動）"),
                      ("體互／用互", f"{_trigram(body_use['body_mutual'])}／{_trigram(body_use['use_mutual'])}"),
                      ("變卦", _trigram(body_use["changed"])),
                      ("體用", f"{relation['label']} ——「{relation['source_text']}」")]
        alternative = derived["qian_kun_relating_mutual"]
        if alternative is not None:
            body_rows.append(("另法", f"乾坤無互，互其變卦 → 上互 {_trigram(alternative['upper'])} · "
                                      f"下互 {_trigram(alternative['lower'])}（與體互、用互孰先，原書未明）"))
    width = max(display_width(k) for k, _ in body_rows)
    for key, value in body_rows:
        rows += _kv(key, value, width=width)
    footer.append(("梅花易數", None, _Citations(derived["evidence"], labels), "《梅花易數》", ()))
    return rows


# ---------------------------------------------------------------------------
# 納甲
# ---------------------------------------------------------------------------

_NAJIA_LABELS = {"palace_shi_ying": "卦宮世應", "najia": "納甲干支", "relatives": "六親", "spirits": "六神",
                 "xunkong": "旬空", "yuepo": "月破", "changed_lines": "變爻", "huitou": "回頭生剋",
                 "trigram_huitou": "卦之回頭克", "hidden": "伏神"}
_MARK = {"void": "旬空", "month_break": "月破"}


def _najia_rows(record, h, footer):
    d = traditions.najia(record, h)
    table = []
    for line in d["lines"]:
        role = {"shi": "世", "ying": "應"}.get(line["role"], "")
        spirit = _SPIRIT[line["spirit"]] if line["spirit"] else "—"
        marks = [_MARK[m] for m in line["marks"]]
        move = changed_text = turn = ""
        if line["moving"]:
            changed = line["changed"]
            move = "○" if line["moving"] == "old_yang" else "×"
            turn = {"sheng": "回頭生", "ke": "回頭剋"}.get(line["turn"], "")
            changed_text = f"{_RELATIVE[changed['relative']]} {changed['stem']}{changed['branch']}{_ELEMENT[changed['element']]}"
            marks += [f"變{_MARK[m]}" for m in line["changed_marks"]]
        table.append([line_name(line["position"], line["yang"]), spirit, _RELATIVE[line["relative"]],
                      f"{line['stem']}{line['branch']}{_ELEMENT[line['element']]}", role, move,
                      changed_text, turn, "・".join(marks)])

    def pillar_text(pillar, unit):
        if pillar["valid"]:
            return f"{pillar['value']}{unit}"
        return f"{unit}柱不明" if pillar["value"] is None else f"{unit}柱無效（{pillar['value']}）"

    day, month = d["pillars"]["day"], d["pillars"]["month"]
    context = [pillar_text(day, "日") + ("" if day["valid"] else "（六神、旬空從略）"),
               pillar_text(month, "月") + ("" if month["valid"] else "（月破從略）")]
    if d["void"]:
        context.append("旬空 " + "".join(d["void"]))
    if d["month_break"]:
        context.append(f"月破 {d['month_break']}")
    rows = ["", "納甲（京房八宮）",
            f"  {h['primary']['name']} · {_PALACE[d['palace']['id']]}宮{_STAGE[d['stage']]}"
            f" · 宮屬{_ELEMENT[d['palace']['element']]}",
            "  " + " · ".join(context)]
    if day["valid"] and not d["time_known"]:
        rows.append("  起卦時刻不明，未能排除晚子時（日柱可能屬次日）")
    elif day["valid"] and d["late_zi"]:
        rows.append("  晚子時（23:00–23:59）起卦：日柱有當日、次日兩說，六神、旬空隨之不同")
    rows += [""] + _table(["爻", "六神", "六親", "干支", "世應", "動", "變爻", "回頭", "空破"], table)
    notes = [("伏神", f"{_RELATIVE[c['relative']]} {c['stem']}{c['branch']}{_ELEMENT[c['element']]}，"
                     f"伏於{line_name(c['position'], c['under_yang'])}下") for c in d["hidden"]]
    if d["trigram_huitou"]:
        notes.append(("卦之回頭克", f"{h['primary']['name']}→{h['relating']['name']}"))
    if notes:
        rows.append("")
        for key, value in notes:
            rows += _kv(key, value)
    if d["moving"]:
        rows.append("  ○ 老陽　× 老陰")
    footer.append(("納甲", None, _Citations(d["evidence"], _NAJIA_LABELS), "《增刪卜易》",
                   ("卦宮世應", "納甲干支", "六親", "六神", "旬空", "月破", "變爻", "回頭生剋", "卦之回頭克", "伏神")))
    return rows


def reference_rows(record, *, text_shown, include=None, details=False):
    """Return (reference rows, source rows) for a validated formed record.

    ``include`` selects sections ("bianzhan", "meihua", "najia"; default all),
    always shown in that order. Human View prints the reference rows after
    Classical Text and the source rows after Casting Record. ``details`` adds
    reader citations (work, 卷, 篇, printed page) for each displayed field.
    """
    include = set(traditions.TRADITIONS) if include is None else set(include)
    if not include or include - set(traditions.TRADITIONS):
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
    width = max(display_width(label) for label, *_ in footer)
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

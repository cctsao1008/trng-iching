"""Generate the page's embedded data blocks from data/*.json (#27).

data/ is the single source. web/index.html embeds two derived JSON blocks:
- <script id="corpus">: the Zhouyi text per hexagram (data/zhouyi.json plus the
  pinned Wikisource URL from data/zhouyi_sources.json);
- <script id="traditions-data">: the 變占 / 梅花 / 納甲 tables used by derive()
  (data/bianzhan.json, meihua.json, najia.json, with source references resolved
  from their *_sources.json files).

Run from the repository root:
    python -m tools.web.build_page_data          # rewrite both blocks in web/index.html
    python -m tools.web.build_page_data --check  # exit 1 if web/index.html is stale

check_parity runs the same comparison, so stale data fails there as well.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
PAGE = ROOT / "web" / "index.html"
CORPUS_KEYS = ("number", "name", "judgment", "lines", "tuan", "image", "line_images", "special_line")
MEIHUA_RULES = ("mutual_trigrams", "mutual_qian_kun_relating", "body_use", "body_use_roles",
                "body_use_mutual", "body_use_relations")


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def cited(refs):
    """The references a reader is shown for one dataset record, by native traditions_view's
    rule: a digital transcription ("text") is dropped when a printed witness of the same
    work supports the same record; exact duplicates are dropped; order is kept."""
    from trng_iching.traditions_view import _WORKS  # the native citation catalog: one rule for both surfaces
    printed = {_WORKS[r["source_id"]][0] for r in refs if _WORKS[r["source_id"]][1] == "print"}
    out = []
    for r in refs:
        work, kind = _WORKS[r["source_id"]]
        if kind == "text" and work in printed:
            continue
        if not any(o["source_id"] == r["source_id"] and o["locator"] == r["locator"] for o in out):
            out.append(r)
    return out


def resolver(name):
    """Return refs -> [{title, url, locator}] for one dataset's paired source file."""
    sources = load(f"{name}_sources")
    if sources.get("dataset") != name:
        raise ValueError(f"{name}_sources.json does not pair with {name}.json")
    table = sources["sources"]

    def resolve(refs):
        return [dict(title=table[r["source_id"]]["title"], url=table[r["source_id"]]["url"],
                     locator=r["locator"]) for r in cited(refs)]
    return resolve


def build_corpus():
    zhouyi, pages = load("zhouyi"), load("zhouyi_sources")["pages"]
    urls = {p["number"]: p["url"] for p in pages}
    return {str(h["number"]): {**{k: h.get(k) for k in CORPUS_KEYS}, "source": urls[h["number"]]}
            for h in zhouyi["hexagrams"]}


def build_traditions():
    bianzhan, meihua, najia = load("bianzhan"), load("meihua"), load("najia")
    rb, rm, rn = resolver("bianzhan"), resolver("meihua"), resolver("najia")
    rules = [dict(id=r["id"], when=r["when"], selectors=r["selectors"], priority=r["priority"],
                  sources=rb(r.get("source_refs", [])))
             for r in bianzhan["conventions"][0]["rules"]]
    mh_rules = {r["id"]: r for r in meihua["conventions"][0]["rules"]}
    profile = najia["profiles"][0]
    tables = profile["tables"]
    najia_rules = {r["id"]: r for r in profile["rules"]}
    pairs = lambda rel: [[e["from"], e["to"]] for e in rel]
    charts = {}
    for h in profile["hexagrams"]:
        charts[str(h["number"])] = dict(
            palace=h["palace_id"], stage=h["palace_stage"], shi=h["shi_position"], ying=h["ying_position"],
            lines=[{k: line[k] for k in ("position", "stem", "branch", "element", "relative")} for line in h["lines"]],
            hidden=[{k: c[k] for k in ("relative", "stem", "branch", "element", "position")}
                    for c in h.get("hidden_candidates", [])],
            sources=rn(h.get("source_refs", profile.get("source_refs", []))))
    clashes = {}
    for r in tables["branch_relations"]:
        if r["kind"] == "six_clash" and len(set(r["branches"])) == 2:
            a, b = r["branches"]
            clashes[a], clashes[b] = b, a
    return dict(
        rules=rules,
        trigrams=[dict(name=t["name"], element=t["element"], bits=t["lines_bottom_to_top"]) for t in meihua["trigrams"]],
        relations=[dict(id=r["id"], label=r["label"], source_text=r["source_text"])
                   for r in meihua["tables"]["body_use_relations"]["rows"]],
        meihuaSources={k: rm(mh_rules[k].get("source_refs", [])) for k in MEIHUA_RULES},
        palaces={p["id"]: p["element"] for p in profile["palaces"]},
        charts=charts,
        generates=pairs(tables["element_relations"]["generates"]),
        overcomes=pairs(tables["element_relations"]["overcomes"]),
        relatives={r["relation_to_palace"]: r["relative"] for r in tables["six_relatives"]},
        spirits=tables["six_spirits"]["order"],
        starts={s["day_stem"]: s["spirit"] for s in tables["six_spirits"]["starts"]},
        voids={r["xun_head"]: r["void_branches"] for r in tables["xunkong"]},
        clashes=clashes,
        monthBreakSources=rn(najia_rules["yuepo"].get("source_refs", [])),
    )


def blocks():
    dump = lambda obj: json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return {"corpus": dump(build_corpus()), "traditions-data": dump(build_traditions())}


def embedded(page):
    return {k: re.search(r'<script type="application/json" id="%s">(.*?)</script>' % k, page, re.S).group(1)
            for k in ("corpus", "traditions-data")}


def stale(page=None):
    """Names of embedded blocks whose JSON differs from what data/ generates."""
    page = page if page is not None else PAGE.read_text(encoding="utf-8")
    want, have = blocks(), embedded(page)
    return [k for k in want if json.loads(have[k]) != json.loads(want[k])]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="report stale blocks; write nothing")
    a = ap.parse_args()
    raw = PAGE.read_bytes()
    newline = "\r\n" if b"\r\n" in raw else "\n"  # keep the checkout's line endings (Windows)
    page = raw.decode("utf-8").replace("\r\n", "\n")
    old = stale(page)
    if a.check:
        print("page data:", "up to date" if not old else "STALE: " + ", ".join(old))
        return 1 if old else 0
    for k, text in blocks().items():
        page = re.sub(r'(<script type="application/json" id="%s">)(.*?)(</script>)' % k,
                      lambda m: m.group(1) + text + m.group(3), page, count=1, flags=re.S)
    PAGE.write_text(page, encoding="utf-8", newline=newline)
    print("rewrote:", ", ".join(old) if old else "nothing changed (already up to date)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

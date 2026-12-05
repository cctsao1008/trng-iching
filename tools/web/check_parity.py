"""Offline Web/native parity check for logic duplicated in web/index.html (#27).

Run from the repository root:  python -m tools.web.check_parity   (needs Node.js)

Extracts the page's own functions and data and compares them with the native
modules. No network, no browser, no files written. Covers:
- assembleLines vs iching.cast_from_lines: all 4096 six-line value sets;
- assemble (hex nibble -> line) vs iching.cast_from_hex: all 16 nibbles per position;
- derive (變占 / 梅花 / 納甲) vs traditions.py: all 4096 sets, rotating day/month pillars;
- pillars (day/hour) vs lunisolar.calculate_four_pillars: random and late-Zi instants;
- solarLookup + solarPillars vs records' table lookup + calculate_four_pillars;
- the embedded corpus / traditions-data blocks vs what data/*.json generates
  (tools/web/build_page_data.py).
"""
import json
import random
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from itertools import product
from pathlib import Path

from trng_iching.iching import YARROW_METHOD, cast_from_hex, cast_from_lines
from trng_iching.lunisolar import BRANCHES, STEMS, calculate_four_pillars
from trng_iching import records
from trng_iching import traditions as T
from tools.web.build_page_data import stale as stale_page_data

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "web" / "index.html"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

NODE = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[1], "utf8");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const grab = id => JSON.parse(html.match(new RegExp('id="' + id + '">([\\s\\S]*?)</script>'))[1]);
function fn(name) {
  const start = html.indexOf("function " + name + "(");
  if (start < 0) throw Error("missing function " + name);
  let i = html.indexOf("{", start), depth = 0;
  for (; i < html.length; i++) { if (html[i] === "{") depth++; else if (html[i] === "}" && --depth === 0) break; }
  return html.slice(start, i + 1);
}
const consts = html.match(/const matrix=\[\[[^\n]*?;/)[0] + "\n" + html.match(/const names=\{"1":[^\n]*?;/)[0];
const src = [consts, ...["assemble", "assembleLines", "pillars", "derive", "solarLookup", "solarPillars"].map(fn)].join("\n");
const api = new Function(src + ";return {assemble,assembleLines,pillars,derive,solarLookup,solarPillars,matrix,triples,names};")();
const corpus = grab("corpus"), traditions = grab("traditions-data");
const table = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
table.rangeMs = [Date.parse(table.range_utc[0]), Date.parse(table.range_utc[1])];
const fig = c => ({lines: c.lines_bottom_to_top, moving: c.moving_lines, primary: c.primary.number, relating: c.relating.number});
const out = {
  lines: input.lines.map(v => fig(api.assembleLines(v, api.matrix, api.triples, api.names))),
  hex: input.hex.map(h => fig(api.assemble(h, api.matrix, api.triples, api.names))),
  derive: input.derive.map(c => {
    const r = {lines_bottom_to_top: c.lines, primary: c.primary, relating: c.moving.length ? c.relating : null, exportRecord: {ganzhi: c.ganzhi}};
    const d = api.derive(r, traditions, corpus);
    return {bz: {id: d.bianzhan.id, sel: d.bianzhan.selection.map(s => [s.name, s.kind, s.label])}, mh: d.meihua,
            nj: {palace: d.najia.palace, element: d.najia.element, rows: d.najia.rows, hidden: d.najia.hidden}};
  }),
  pillars: input.instants.map(ms => api.pillars(ms)),
  solar: input.solar.map(ms => { const x = api.solarLookup(table, ms); return x && {...x, ...api.solarPillars(ms, x.bucket)}; }),
  corpus,
};
process.stdout.write(JSON.stringify(out));
"""

E = {"metal": "金", "wood": "木", "water": "水", "fire": "火", "earth": "土"}
REL = {"parent": "父母", "offspring": "子孫", "officer": "官鬼", "wealth": "妻財", "sibling": "兄弟"}
PAL = {"qian": "乾", "kun": "坤", "li": "離", "xun": "巽", "kan": "坎", "zhen": "震", "dui": "兌", "gen": "艮"}
STAGE = {"pure": "本宮", "gen1": "一世", "gen2": "二世", "gen3": "三世", "gen4": "四世", "gen5": "五世",
         "wandering": "遊魂", "returning": "歸魂"}
SPIRIT = {"qinglong": "青龍", "zhuque": "朱雀", "gouchen": "勾陳", "tengshe": "螣蛇", "baihu": "白虎", "xuanwu": "玄武"}


def fmt(t):
    return t["name"] + E[t["element"]]


def native_derive(c, corpus):
    h = cast_from_lines(c["lines"])
    h = {**h, "primary": {"number": h["primary"]["number"]}, "relating": {"number": h["relating"]["number"]}}
    b = T.bianzhan(h)
    sel = []
    for s in b["selections"]:
        hx = corpus[str(s["number"])]
        if s["kind"] == "line":
            sel += [[hx["name"], "line", hx["lines"][p - 1]["label"]] for p in s["positions"]]
        elif s["kind"] == "judgment":
            sel.append([hx["name"], "judgment", "卦辭"])
        else:
            sel.append([hx["name"], "special_line", hx["special_line"]["label"]])
    m = T.meihua(h)
    body = None
    if m["body_use"]:
        bu = m["body_use"]
        body = dict(body=fmt(bu["body"]), use=fmt(bu["use"]), upper=bu["body_half"] == "upper",
                    bodyMutual=fmt(bu["body_mutual"]), useMutual=fmt(bu["use_mutual"]),
                    changed=fmt(bu["changed"]), relation=bu["relation"]["label"])
    qk = m["qian_kun_relating_mutual"]
    n = T.najia({"ganzhi": c["ganzhi"], "timestamp": "2026-01-01T12:00:00+08:00"}, h)
    rows = []
    for line in n["lines"]:
        marks = [{"void": "旬空", "month_break": "月破"}[x] for x in line["marks"]]
        marks += [{"void": "變旬空", "month_break": "變月破"}[x] for x in line["changed_marks"]]
        ch = line["changed"]
        rows.append(dict(spirit=SPIRIT[line["spirit"]] if line["spirit"] else "", relative=REL[line["relative"]],
                         stem=line["stem"] + line["branch"] + E[line["element"]],
                         role={"shi": "世", "ying": "應", None: ""}[line["role"]],
                         moving={"old_yang": "○", "old_yin": "×", None: ""}[line["moving"]],
                         changed=(REL[ch["relative"]] + " " + ch["stem"] + ch["branch"] + E[ch["element"]]) if ch else "",
                         turn={"sheng": "回頭生", "ke": "回頭剋", None: ""}[line["turn"]], marks="・".join(marks)))
    num = str(h["primary"]["number"])
    hidden = [REL[x["relative"]] + " " + x["stem"] + x["branch"] + E[x["element"]] + "，伏於"
              + corpus[num]["lines"][x["position"] - 1]["label"] + "下" for x in n["hidden"]]
    if n["trigram_huitou"]:
        hidden.append("卦之回頭克：" + corpus[num]["name"] + " → " + corpus[str(h["relating"]["number"])]["name"])
    return dict(bz=dict(id=b["rule"], sel=sel), upper=fmt(m["mutual"]["upper"]), lower=fmt(m["mutual"]["lower"]),
                body=body, alt=(fmt(qk["upper"]) + " / " + fmt(qk["lower"])) if qk else None,
                palace=PAL[n["palace"]["id"]] + "宮" + STAGE[n["stage"]], element=E[n["palace"]["element"]],
                rows=rows, hidden=hidden)


def main():
    rng = random.Random(27)
    sexagenary = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
    all_lines = [list(v) for v in product([6, 7, 8, 9], repeat=6)]
    derive_cases = []
    for i, v in enumerate(all_lines):
        c = cast_from_lines(v)
        derive_cases.append(dict(lines=v, primary=c["primary"]["number"], relating=c["relating"]["number"],
                                 moving=c["moving_lines"],
                                 ganzhi=dict(year=None, month=sexagenary[(7 * i) % 60] if i % 17 else None,
                                             day=sexagenary[i % 60] if i % 13 else None, hour=None)))
    hexes = ["".join(rng.choice("0123456789abcdef") for _ in range(6)) for _ in range(2000)]
    hexes += [d * 6 for d in "0123456789abcdef"]
    lo = int((datetime(1901, 2, 1, tzinfo=timezone.utc) - EPOCH).total_seconds() * 1000)
    hi = int((datetime(2100, 12, 1, tzinfo=timezone.utc) - EPOCH).total_seconds() * 1000)
    instants = [rng.randrange(lo, hi) for _ in range(3000)]
    for _ in range(500):  # 22:59-00:01 local edges (late Zi)
        day = datetime(1950, 1, 1, tzinfo=timezone(timedelta(hours=8))) + timedelta(days=rng.randrange(50000))
        t = day.replace(hour=22) + timedelta(minutes=59 + rng.randrange(62), milliseconds=rng.choice([0, 1, 999]))
        instants.append(int((t - EPOCH).total_seconds() * 1000))
    table = json.load(open(ROOT / "web" / "solar_terms.json", encoding="utf-8"))
    solar = [rng.randrange(lo, hi) for _ in range(3000)]
    for first, _, delta in rng.sample(table["boundaries"], 500):
        solar += [first - 1, first, first - delta - 1, first - delta]

    payload = json.dumps(dict(lines=all_lines, hex=hexes, derive=derive_cases, instants=instants, solar=solar))
    res = subprocess.run(["node", "-e", NODE, str(PAGE), str(ROOT / "web" / "solar_terms.json")],
                         input=payload, capture_output=True, text=True, encoding="utf-8", check=True)  # not the Windows locale (cp950)
    js = json.loads(res.stdout)
    corpus = js["corpus"]
    fails = {}

    def bad(key, case):
        fails.setdefault(key, []).append(case)

    for v, got in zip(all_lines, js["lines"]):
        c = cast_from_lines(v)
        if got != dict(lines=c["lines_bottom_to_top"], moving=c["moving_lines"],
                       primary=c["primary"]["number"], relating=c["relating"]["number"]):
            bad("assembleLines", v)
    for hx, got in zip(hexes, js["hex"]):
        c = cast_from_hex(hx, method=YARROW_METHOD)
        if (got["lines"], got["primary"], got["relating"]) != (c["lines_bottom_to_top"], c["primary"]["number"], c["relating"]["number"]):
            bad("assemble", hx)
    for c, got in zip(derive_cases, js["derive"]):
        n = native_derive(c, corpus)
        mh = got["mh"]
        js_body = {k: mh["body"][k] for k in n["body"]} if mh["body"] and n["body"] else mh["body"]
        if (got["bz"] != n["bz"] or (mh["upper"], mh["lower"]) != (n["upper"], n["lower"])
                or js_body != n["body"] or mh.get("alternative") != n["alt"]
                or (got["nj"]["palace"], got["nj"]["element"]) != (n["palace"], n["element"])
                or [{k: r[k] for k in n["rows"][0]} for r in got["nj"]["rows"]] != n["rows"]
                or got["nj"]["hidden"] != n["hidden"]):
            bad("derive", c["lines"])
    for ms, got in zip(instants, js["pillars"]):
        p = calculate_four_pillars(cast_time_utc=EPOCH + timedelta(milliseconds=ms), sun_longitude_degrees=None)
        if (got["day"], got["hour"]) != (p["day"], p["hour"]):
            bad("pillars", ms)
    for ms, got in zip(solar, js["solar"]):
        x = records._solar_buckets(ms)
        if x is None or got is None:
            if (x is None) != (got is None):
                bad("solar", ms)
            continue
        p = calculate_four_pillars(cast_time_utc=EPOCH + timedelta(milliseconds=ms),
                                   sun_longitude_degrees=x[1] * 15 + 7.5)
        if (got["term"], got["bucket"], got["year"], got["month"]) != (x[0], x[1], p["year"], p["month"]):
            bad("solar", ms)

    counts = dict(assembleLines=len(all_lines), assemble=len(hexes), derive=len(derive_cases),
                  pillars=len(instants), solar=len(solar))
    for key, total in counts.items():
        print(f"{key:14s} {total - len(fails.get(key, [])):6d}/{total} identical"
              + (f"  first mismatches: {fails[key][:3]}" if key in fails else ""))
    old = stale_page_data()
    print("page data      " + ("up to date with data/*.json" if not old else
                               "STALE: " + ", ".join(old) + " (run: python -m tools.web.build_page_data)"))
    return 1 if fails or old else 0


if __name__ == "__main__":
    sys.exit(main())

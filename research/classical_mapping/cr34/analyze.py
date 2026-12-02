#!/usr/bin/env python3
"""CR-34 one-off research analysis (issue #23, protocol v1.1).

Not part of the CLI. Reads repository data read-only; never writes to data/.

  python3 -I analyze.py validate ANNOTATION.json
  python3 -I analyze.py diff A.json B.json            # disagreements only, no scoring
  python3 -I analyze.py run RECONCILED.json OUT.json  # full analysis (reconciled input only)

The `run` command refuses any input whose "annotator" is not "reconciled",
unless --synthetic is given (used only to exercise the code on fake data).
"""
import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEED = 20261202
B = 9999
CATS = set("APBCGRMK")
TRIGRAM_ORDER = "乾兌離震巽坎艮坤"


# --------------------------------------------------------------------------- inputs

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_structure():
    """Parse _TRIGRAMS and _KING_WEN_MATRIX from iching.py without executing it."""
    tree = ast.parse((ROOT / "iching.py").read_text(encoding="utf-8"))
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", None)
            if name in ("_TRIGRAMS", "_KING_WEN_MATRIX"):
                values[name] = ast.literal_eval(node.value)
    trigrams = values["_TRIGRAMS"]
    bits_to_name = {bits: name for name, bits in trigrams}
    figures = {}
    for lower, row in enumerate(values["_KING_WEN_MATRIX"]):
        for upper, number in enumerate(row):
            bits = trigrams[lower][1] + trigrams[upper][1]  # bottom-to-top
            figures[number] = {
                "lower": trigrams[lower][0],
                "upper": trigrams[upper][0],
                "nuclear_lower": bits_to_name[bits[1:4]],
                "nuclear_upper": bits_to_name[bits[2:5]],
            }
    assert sorted(figures) == list(range(1, 65))
    return figures


def load_target():
    z = json.loads((ROOT / "data" / "zhouyi.json").read_text(encoding="utf-8"))
    keys, names = [], {}
    for h in z["hexagrams"]:
        n = h["number"]
        names[n] = h["name"]
        keys.append(f"{n:03d}-J")
        assert [line["position"] for line in h["lines"]] == [1, 2, 3, 4, 5, 6]
        keys.extend(f"{n:03d}-{p}" for p in range(1, 7))
    assert len(keys) == 448
    return keys, names


def load_lexicon():
    return json.loads((HERE / "lexicon.json").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- units

def validate(ann, keys):
    errors = []
    if set(ann["passages"]) != set(keys):
        missing = sorted(set(keys) - set(ann["passages"]))
        extra = sorted(set(ann["passages"]) - set(keys))
        errors.append(f"key mismatch: missing={missing[:5]} extra={extra[:5]}")
    for key, units in ann["passages"].items():
        for u in units:
            if u.get("cat") not in CATS:
                errors.append(f"{key}: bad cat {u}")
            lem = u.get("lemma")
            if not (isinstance(lem, str) and lem) and not (
                    isinstance(lem, list) and lem and all(isinstance(x, str) and x for x in lem)):
                errors.append(f"{key}: bad lemma {u}")
            if not isinstance(u.get("surface"), str) or not u["surface"]:
                errors.append(f"{key}: missing surface {u}")
            if not isinstance(u.get("n", 1), int) or u.get("n", 1) < 1:
                errors.append(f"{key}: bad n {u}")
            for mk, mv in (u.get("mods") or {}).items():
                if mk not in ("K", "M") or not isinstance(mv, str) or not mv:
                    errors.append(f"{key}: bad mods {u}")
    return errors


def orth(lemma, x11=False):
    if lemma.startswith("涂[road]") or lemma == "涂[road]":
        lemma = "塗[road]"
    if x11:
        for a, b in (("胄", "冑"), ("鼈", "鱉"), ("螺", "蠃")):
            lemma = lemma.replace(a, b)
    return lemma


def bare(lemma):
    return lemma.split("[", 1)[0]


def passage_units(units, *, mode="M1", x11=False, block_name=None, occurrences=False):
    """Return {(cat, lemma): weight} for one passage."""
    out = {}

    def add(key, w):
        if block_name is not None and bare(key[1]) == block_name:
            return  # X10: name-identical unit removed (fixed original block)
        out[key] = out.get(key, 0) + w if occurrences else 1

    for u in units:
        w = u.get("n", 1)
        if mode == "M0":
            surf = u["surface"]
            lem = u["lemma"]
            if isinstance(lem, str) and lem.endswith("[road]"):
                surf = surf.replace("涂", "塗")
            add((u["cat"], surf), w)
            continue
        lemmas = u["lemma"] if isinstance(u["lemma"], list) else [u["lemma"]]
        for lem in lemmas:
            add((u["cat"], orth(lem, x11)), w)
        for mk, mv in (u.get("mods") or {}).items():
            add((mk, orth(mv, x11)), w)
    return out


# --------------------------------------------------------------------------- lexicon

def predicted_sets(lex, *, mode="M1", extra=(), x11=False):
    sets = {t: set() for t in TRIGRAM_ORDER}
    for e in lex["L1"]:
        if mode == "M0":
            sets[e["trigram"]].add((e["m1"][0][0], e["entry"].replace("涂", "塗")))
        else:
            sets[e["trigram"]].update((c, orth(l, x11)) for c, l in e["m1"])
    for group in extra:
        for e in lex["extensions"][group]:
            sets[e["trigram"]].update((c, orth(l, x11)) for c, l in e["m1"])
    return sets


# --------------------------------------------------------------------------- statistics

def hit_matrix(ann, keys, names, figures, sets, *, rule="R0", mode="M1", x11=False,
               x10=False, occurrences=False, subset=None):
    """hits[b, f]: weighted matched units of block b under figure f; tot[b]: block total."""
    hits = np.zeros((64, 64), dtype=np.int64)
    tot = np.zeros(64, dtype=np.int64)
    lemma_rows = []
    for key in keys:
        n = int(key[:3])
        if subset == "J" and not key.endswith("-J"):
            continue
        if subset == "L" and key.endswith("-J"):
            continue
        units = passage_units(ann["passages"][key], mode=mode, x11=x11,
                              block_name=names[n] if x10 else None, occurrences=occurrences)
        for unit, w in units.items():
            tot[n - 1] += w
            row = []
            for f in range(1, 65):
                fig = figures[f]
                tri = [fig["lower"], fig["upper"]]
                if rule == "R1":
                    tri += [fig["nuclear_lower"], fig["nuclear_upper"]]
                m = any(unit in sets[t] for t in tri)
                hits[n - 1, f - 1] += w * m
                row.append(m)
            lemma_rows.append((key, unit, w, row))
    return hits, tot, lemma_rows


def score(hits, tot, assign):
    return hits[np.arange(64), assign].sum() / tot.sum()


def permutations(seed=SEED, b=B):
    rng = np.random.default_rng(seed)
    return np.array([rng.permutation(64) for _ in range(b)])


def pair_permutations(b=B):
    """X9: permute 32 King Wen pair-figures over 32 pair-blocks, random orientation."""
    rng = np.random.default_rng([SEED, 9])
    out = np.empty((b, 64), dtype=np.int64)
    for i in range(b):
        order = rng.permutation(32)
        flip = rng.integers(0, 2, size=32)
        for blk_pair, fig_pair in enumerate(order):
            a, c = 2 * fig_pair, 2 * fig_pair + 1
            if flip[blk_pair]:
                a, c = c, a
            out[i, 2 * blk_pair], out[i, 2 * blk_pair + 1] = a, c
    return out


def summarize(hits, tot, sets, perms, *, ceiling_hits=None):
    identity = np.arange(64)
    total = int(tot.sum())
    if total == 0:
        return {"total_units": 0, "undefined": True}
    obs_num = int(hits[identity, identity].sum())
    null_num = hits[np.arange(64)[None, :], perms].sum(axis=1)
    t_obs = obs_num / total
    t_null = null_num / total
    p = (1 + int((null_num >= obs_num).sum())) / (len(perms) + 1)
    out = {
        "observed_matched": obs_num, "total_units": total, "T_obs": t_obs,
        "null_mean": float(t_null.mean()), "null_q025": float(np.quantile(t_null, 0.025)),
        "null_q975": float(np.quantile(t_null, 0.975)),
        "diff_pp": 100 * (t_obs - float(t_null.mean())), "p_one_sided": p,
        "B": int(len(perms)),
    }
    if ceiling_hits is not None:
        t_max = ceiling_hits / total
        out["ceiling_matched"] = int(ceiling_hits)
        out["T_max"] = t_max
        denom = t_max - out["null_mean"]
        out["normalized_excess"] = (t_obs - out["null_mean"]) / denom if denom > 0 else None
    # equal-weight block mean (zero-unit blocks excluded and counted)
    nz = tot > 0
    out["zero_unit_blocks"] = int((~nz).sum())
    out["equal_weight_block_mean_obs"] = float((hits[identity, identity][nz] / tot[nz]).mean())
    null_eq = (hits[np.arange(64)[None, :], perms][:, nz] / tot[nz]).mean(axis=1)
    out["equal_weight_block_mean_null"] = float(null_eq.mean())
    return out


def lobo(hits, tot, perms):
    identity = np.arange(64)
    obs_hits = hits[identity, identity]
    null_hits = hits[np.arange(64)[None, :], perms]  # (B, 64)
    full = obs_hits.sum() / tot.sum() - (null_hits.sum(axis=1) / tot.sum()).mean()
    rows = []
    for b in range(64):
        denom = tot.sum() - tot[b]
        if denom <= 0:
            rows.append({"block": b + 1, "undefined": True})
            continue
        o = (obs_hits.sum() - obs_hits[b]) / denom
        nl = ((null_hits.sum(axis=1) - null_hits[:, b]) / denom).mean()
        rows.append({"block": b + 1, "excess_without": float(o - nl),
                     "influence": float(full - (o - nl))})
    rows.sort(key=lambda r: -abs(r.get("influence", 0)))
    return {"full_excess": float(full), "blocks": rows}


def ceiling(ann, keys, sets, **kw):
    allset = set().union(*sets.values())
    c = 0
    for key in keys:
        for unit, w in passage_units(ann["passages"][key], **kw).items():
            c += w * (unit in allset)
    return c


def analysis(ann, keys, names, figures, lex, perms, pair_perms, *, rule="R0", mode="M1",
             extra=(), x11=False, x10=False, occurrences=False, nullset="full", detail=False):
    sets = predicted_sets(lex, mode=mode, extra=extra, x11=x11)
    kw = dict(rule=rule, mode=mode, x11=x11, x10=x10, occurrences=occurrences)
    hits, tot, rows = hit_matrix(ann, keys, names, figures, sets, **kw)
    ceil = ceiling(ann, keys, sets, mode=mode, x11=x11,
                   occurrences=occurrences) if not x10 else None
    if x10:
        allset = set().union(*sets.values())
        ceil = sum(w * (u in allset) for _, u, w, _ in rows)
    use = pair_perms if nullset == "pairs" else perms
    res = summarize(hits, tot, sets, use, ceiling_hits=ceil)
    res["config"] = {"rule": rule, "mode": mode, "extra": list(extra), "x11": x11,
                     "x10": x10, "occurrences": occurrences, "null": nullset}
    res["predicted_set_sizes"] = {t: len(s) for t, s in sets.items()}
    if detail:
        res["lobo"] = lobo(hits, tot, use)
        for sub in ("J", "L"):
            h, t, _ = hit_matrix(ann, keys, names, figures, sets, subset=sub, **kw)
            res[f"subset_{sub}"] = summarize(h, t, sets, use)
        lemma_stats = {}
        for key, unit, w, row in rows:
            s = lemma_stats.setdefault(f"{unit[0]}:{unit[1]}", {"units": 0, "matched_obs": 0,
                                                                 "base_rate": 0.0})
            n = int(key[:3])
            s["units"] += w
            s["matched_obs"] += w * row[n - 1]
            s["base_rate"] = sum(row) / 64  # share of figures predicting this lemma
        res["per_lemma"] = dict(sorted(lemma_stats.items(), key=lambda kv: -kv[1]["units"]))
        res["unmatched_lemmas_obs"] = sorted({f"{u[0]}:{u[1]}" for key, u, w, row in rows
                                              if not row[int(key[:3]) - 1]})
        res["per_hexagram_obs"] = {str(b + 1): [int(hits[b, b]), int(tot[b])] for b in range(64)}
    return res


# --------------------------------------------------------------------------- commands

def cmd_validate(path):
    keys, _ = load_target()
    ann = json.loads(Path(path).read_text(encoding="utf-8"))
    errs = validate(ann, keys)
    n_units = sum(len(v) for v in ann["passages"].values())
    print(f"{path}: annotator={ann.get('annotator')} passages={len(ann['passages'])} "
          f"units={n_units} errors={len(errs)}")
    for e in errs[:50]:
        print("  ", e)
    return 1 if errs else 0


def cmd_diff(a_path, b_path):
    keys, _ = load_target()
    a = json.loads(Path(a_path).read_text(encoding="utf-8"))
    b = json.loads(Path(b_path).read_text(encoding="utf-8"))
    for ann, p in ((a, a_path), (b, b_path)):
        errs = validate(ann, keys)
        if errs:
            print(f"{p}: {len(errs)} validation errors; fix first")
            return 1
    n_dis = 0
    for key in keys:
        ua = passage_units(a["passages"][key])
        ub = passage_units(b["passages"][key])
        sa = {(u["cat"], u["surface"]) for u in a["passages"][key]}
        sb = {(u["cat"], u["surface"]) for u in b["passages"][key]}
        if set(ua) != set(ub) or sa != sb:
            n_dis += 1
            print(f"{key}\n  only {a.get('annotator')}: {sorted(set(ua) - set(ub))} "
                  f"surf {sorted(sa - sb)}\n  only {b.get('annotator')}: "
                  f"{sorted(set(ub) - set(ua))} surf {sorted(sb - sa)}")
    print(f"passages with disagreement: {n_dis} / {len(keys)}")
    return 0


def cmd_run(path, out_path, synthetic):
    keys, names = load_target()
    ann = json.loads(Path(path).read_text(encoding="utf-8"))
    if ann.get("annotator") != "reconciled" and not synthetic:
        print("refusing: run requires the reconciled annotation file")
        return 2
    errs = validate(ann, keys)
    if errs:
        print(f"{len(errs)} validation errors")
        return 1
    figures = load_structure()
    lex = load_lexicon()
    perms = permutations()
    pair_perms = pair_permutations()
    results = {
        "protocol": "CR-34 v1.1",
        "inputs": {
            "annotation": {"path": str(path), "sha256": sha256(path)},
            "lexicon_sha256": sha256(HERE / "lexicon.json"),
            "codebook_sha256": sha256(HERE / "codebook.md"),
            "zhouyi_sha256": sha256(ROOT / "data" / "zhouyi.json"),
            "iching_sha256": sha256(ROOT / "iching.py"),
            "analyze_sha256": sha256(__file__),
        },
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__,
                        "seed": SEED, "B": B, "generator": "numpy.random.default_rng (PCG64)",
                        "pair_null_seed": [SEED, 9]},
        "synthetic": bool(synthetic),
    }
    run = lambda **kw: analysis(ann, keys, names, figures, lex, perms, pair_perms, **kw)
    results["primary"] = run(detail=True)
    results["exploratory"] = {
        "X1_R1": run(rule="R1"),
        "X2_M0": run(mode="M0"),
        "X3_Eq": run(extra=("X3_Eq_eligible",)),
        "X4_Sscope": run(extra=("X4_Sscope",)),
        "X5_E08": run(extra=("X5_E08",)),
        "X6_E09": run(extra=("X6_E09",)),
        "X8_occurrences": run(occurrences=True),
        "X9_pair_null": run(nullset="pairs"),
        "X10_name_removed": run(x10=True),
        "X11_orthography": run(x11=True),
    }
    Path(out_path).write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n",
                              encoding="utf-8")
    p = results["primary"]
    print(f"primary: T_obs={p['T_obs']:.4f} ({p['observed_matched']}/{p['total_units']}) "
          f"null_mean={p['null_mean']:.4f} p={p['p_one_sided']:.4f}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate").add_argument("file")
    d = sub.add_parser("diff")
    d.add_argument("a")
    d.add_argument("b")
    r = sub.add_parser("run")
    r.add_argument("file")
    r.add_argument("out")
    r.add_argument("--synthetic", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "validate":
        return cmd_validate(a.file)
    if a.cmd == "diff":
        return cmd_diff(a.a, a.b)
    return cmd_run(a.file, a.out, a.synthetic)


if __name__ == "__main__":
    sys.exit(main())

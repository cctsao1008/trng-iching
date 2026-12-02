#!/usr/bin/env python3
"""CR-34 post-hoc annotation-sensitivity disclosure (owner decision, 2026-12-03).

Runs the frozen analyze.py functions unchanged (same lexicon, rules, seed,
permutations) on each sealed raw annotation pass and on the reconciled file,
and writes the three results side by side. Not a re-annotation, not a new
model, and it does not replace the primary result of record (results.json).

  python3 -I sensitivity.py OUT.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I
import analyze as A  # noqa: E402  (frozen module, imported unchanged)

PASSES = ("claude", "chatgpt", "reconciled")


def run_one(name, keys, names, figures, lex, perms, pair_perms):
    path = A.HERE / "annotations" / f"{name}.json"
    ann = json.loads(path.read_text(encoding="utf-8"))
    errs = A.validate(ann, keys)
    if errs:
        raise SystemExit(f"{name}: {len(errs)} validation errors")
    run = lambda **kw: A.analysis(ann, keys, names, figures, lex, perms, pair_perms, **kw)
    return {
        "annotation_sha256": A.sha256(path),
        "primary": run(),
        "exploratory": {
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
        },
    }


def main(out):
    keys, names = A.load_target()
    figures = A.load_structure()
    lex = A.load_lexicon()
    perms = A.permutations()
    pair_perms = A.pair_permutations()
    result = {
        "kind": "CR-34 post-hoc annotation-sensitivity disclosure; does not replace results.json",
        "inputs": {
            "lexicon_sha256": A.sha256(A.HERE / "lexicon.json"),
            "codebook_sha256": A.sha256(A.HERE / "codebook.md"),
            "analyze_sha256": A.sha256(A.HERE / "analyze.py"),
            "zhouyi_sha256": A.sha256(A.ROOT / "data" / "zhouyi.json"),
            "iching_sha256": A.sha256(A.ROOT / "iching.py"),
        },
        "environment": {"python": sys.version.split()[0], "numpy": A.np.__version__,
                        "seed": A.SEED, "B": A.B, "pair_null_seed": [A.SEED, 9]},
        "passes": {p: run_one(p, keys, names, figures, lex, perms, pair_perms) for p in PASSES},
    }
    Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for p in PASSES:
        r = result["passes"][p]["primary"]
        print(f"{p:11} {r['observed_matched']}/{r['total_units']} T={r['T_obs']:.4f} "
              f"null={r['null_mean']:.4f} p={r['p_one_sided']:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])

#!/usr/bin/env python3
"""Eval ND 135/2020/NĐ-CP temporal amendment over Article 169 (retirement age)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inference  # noqa: E402
import versioning  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "data" / "raw" / "lld2019_labor.md"
AMEND = ROOT / "data" / "dev_amend" / "nd135_2020_tuoi_nghi_huu.md"
NAME = "nd135_labor"
PRE = "2020-12-31"
POST = "2021-01-01"


def _apply_once():
    versioning.write_outputs(versioning.apply_series(BASE, [AMEND], NAME))


def _active_at(date):
    rows = versioning.read_jsonl(versioning.path_of(NAME, "versions"))
    return versioning.active_rows(rows, date)


def _focus(active, code="LLD2019.D169"):
    out = {}
    for r in active:
        if r["id"] == code or r["id"].startswith(code + "."):
            out[r["id"]] = {"version": r["version"], "previous_version": r.get("previous_version"),
                            "effective_from": r.get("effective_from"), "effective_to": r.get("effective_to"),
                            "text": r.get("text")}
    return out


def _snapshot(date):
    versions = versioning.path_of(NAME, "versions")
    tag = inference._tag(str(versions), date)
    program, n_units, n_exc, n_rules = inference.render_program(str(BASE), str(versions), date)
    out = inference.OUT_DIR / f"a9_{Path(BASE).stem}_{tag}.pl"
    versioning.write_text(program, out)
    return {"date": date, "program": str(out.relative_to(ROOT)), "n_units": n_units,
            "n_exceptions": n_exc, "n_rules": n_rules, "versions": _focus(_active_at(date))}
def main():
    _apply_once()
    pre, post = _snapshot(PRE), _snapshot(POST)
    pre_v, post_v = pre["versions"], post["versions"]

    impact = {}
    ipath = versioning.path_of(NAME, "impact", "json")
    if ipath.exists():
        impact = json.loads(ipath.read_text(encoding="utf-8"))

    assert pre_v["LLD2019.D169.K2"]["version"] == 1
    assert pre_v["LLD2019.D169.K2"]["effective_to"] == POST
    assert post_v["LLD2019.D169.K2"]["effective_from"] == POST
    assert post_v["LLD2019.D169.K2"]["version"] == 2
    assert post_v["LLD2019.D169.K2"]["previous_version"] == 1
    assert pre_v["LLD2019.D169.K2"]["text"] != post_v["LLD2019.D169.K2"]["text"]
    assert pre["n_units"] == post["n_units"]
    assert set(impact) == {"LLD2019.D169.K3", "LLD2019.D169.K4"}

    focus = ("LLD2019.D169.K2", "LLD2019.D169.K3", "LLD2019.D169.K4")
    results = {
        "metadata": {"amendment": "ND135/2020/NĐ-CP", "effective_from": POST,
                     "base": Path(BASE).stem, "name": NAME},
        "pre_amendment": {"date": PRE, "versions": {k: pre_v[k] for k in focus if k in pre_v}},
        "post_amendment": {"date": POST, "versions": {k: post_v[k] for k in focus if k in post_v}},
        "impact_set": impact,
        "scesp_snapshots": {
            "pre": {"date": pre["date"], "program": pre["program"], "n_units": pre["n_units"],
                    "n_exceptions": pre["n_exceptions"], "n_rules": pre["n_rules"]},
            "post": {"date": post["date"], "program": post["program"], "n_units": post["n_units"],
                     "n_exceptions": post["n_exceptions"], "n_rules": post["n_rules"]},
        },
    }
    out_json = ROOT / "results" / "labor_temporal_nd135_verified.json"
    out_md = ROOT / "results" / "labor_temporal_nd135_verified.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = ["# Time-Aware Amendment — ND 135/2020/NĐ-CP over Article 169\n",
          f"**Base:** `{Path(BASE).name}`  ",
          f"**Amendment:** ND 135/2020/NĐ-CP, effective **{POST}**  \n",
          "## Half-open version interval split\n",
          "| Unit | Pre (2020-12-31) | Post (2021-01-01) |",
          "|------|-------------------|--------------------|"]
    for code in ("LLD2019.D169.K2", "LLD2019.D169.K3"):
        pk, qk = pre_v.get(code, {}), post_v.get(code, {})
        md.append(f"| `{code}` | v{pk.get('version')} -> closes {POST} | "
                  f"v{qk.get('version')} (prev={qk.get('previous_version')}) -> opens {POST} |")
    md += ["\n## Compiled in-force snapshots (s(CASP))\n",
           "| Date | program | in_force units |",
           "|------|---------|----------------|",
           f"| {PRE} | `{pre['program']}` | {pre['n_units']} |",
           f"| {POST} | `{post['program']}` | {post['n_units']} |",
           "\n## Impact set (dependent referers)\n"]
    if impact:
        for k, v in impact.items():
            md.append(f"- `{k}`: {', '.join(v)}")
    else:
        md.append("- (khong co)")
    md.append("")
    out_md.write_text("\n".join(md), encoding="utf-8")

    print(json.dumps({"pre": {"n_units": pre["n_units"], "D169.K2": pre_v.get("LLD2019.D169.K2")},
                      "post": {"n_units": post["n_units"], "D169.K2": post_v.get("LLD2019.D169.K2")},
                      "impact": impact}, ensure_ascii=False, indent=2))
    print(f"wrote {out_json}")
    print(f"wrote {out_md}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())


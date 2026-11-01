#!/usr/bin/env python3
"""Check file integrity, clean notebooks and scientific consistency without a solver."""
import argparse
import ast
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FIGURES = (2, 4, 6, 10, 12, 13)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(a, b, tol=1e-10):
    return math.isclose(a, b, rel_tol=tol, abs_tol=tol)


def scientific_checks(base):
    read = lambda n, name: json.loads((base / f"fig{n}_items" / name).read_text())
    ref, search, check = [read(2, f"{n}.json") for n in ("reference", "search", "check")]
    require(len(ref["topologies"]) == 3, "Figure 2: expected three reference regions")
    accepted = {i for i, c in enumerate(check["candidates"]) if c["accepted"]}
    grouped = [i for group in check["groups"] for i in group]
    require(set(grouped) == accepted and len(grouped) == len(accepted), "Figure 2: duplicate groups must partition accepted draws")
    for c in check["candidates"]:
        require(close(c["error"], abs(c["E"] / ref["target"] - 1)), "Figure 2: candidate error disagrees with response")
        require(c["accepted"] == (c["error"] <= ref["tolerance"]), "Figure 2: inconsistent acceptance")
    require(0 <= check["cover_fraction"] <= 1, "Figure 2: coverage outside [0,1]")
    with (base / "fig4_items/truss_nodes.csv").open() as stream:
        nodes = list(csv.DictReader(stream))
    with (base / "fig4_items/truss_edges.csv").open() as stream:
        edges = [(int(r["i"]), int(r["j"])) for r in csv.DictReader(stream)]
    require(len(nodes) == 14 and len(edges) == 32, "Figure 4: graph dimensions")
    require(all(0 <= i < len(nodes) and 0 <= j < len(nodes) and i != j for i, j in edges), "Figure 4: invalid edge")
    seen = {0}
    while True:
        expanded = seen | {j for i, j in edges if i in seen} | {i for i, j in edges if j in seen}
        if expanded == seen:
            break
        seen = expanded
    require(len(seen) == len(nodes), "Figure 4: disconnected graph")
    a, b, c = [read(10, f"panel_{s}.json") for s in "abc"]
    norm = lambda v: math.sqrt(sum(x*x for x in v))
    rel = lambda x,y: norm([u-v for u,v in zip(x,y)]) / norm(y)
    require(len(a["eps"]) == len(a["predicted"]) == len(a["measured"]) == len(a["target"]) == 161,
            "Figure 10: curve lengths")
    for label, x, y in [("design_agreement", a["predicted"], a["target"]),
                        ("prediction_error", a["predicted"], a["measured"]),
                        ("realised_target_error", a["measured"], a["target"])]:
        require(close(b["errors"][label], rel(x,y)), f"Figure 10: {label} normalization")
    require(b["n"] == len(b["curves"]) == len(b["peaks"]) == 6, "Figure 10: repeats")
    for values, peak in zip(b["curves"], b["peaks"]):
        require(len(values) == len(a["eps"]) and math.isfinite(peak) and peak > 0, "Figure 10: virtual repeat data")
    pc, pd = read(12, "panel_c.json"), read(12, "panel_d.json")
    counts = [pc["reached"][s] for s in pc["stages"]]
    require(all(a >= b for a,b in zip(counts, counts[1:])), "Figure 12: stage counts increase")
    require(counts[-1] == 0 and pd["target_error"]["measured"] is None, "Figure 12: no measurements expected")
    require(sum(v["count"] for v in pc["exclusions"].values()) + pc["n_selected"] == counts[0],
            "Figure 12: exclusions plus selected must account for all attempts")
    require(close(pd["validity"]["share"], counts[1] / counts[0]), "Figure 12: validity denominator")
    require(len(pd["target_error"]["errors"]) == counts[2], "Figure 12: checked-error count")
    require(close(pd["target_error"]["within_tolerance_share"], counts[3] / counts[2]),
            "Figure 12: target-match denominator")
    require(close(pd["coverage"]["share"], sum(pd["coverage"]["covered"]) / len(pd["coverage"]["covered"])),
            "Figure 12: coverage denominator")
    pb, pc, pd = [read(13, f"panel_{s}.json") for s in "bcd"]
    for s in pb["starts"]:
        require(s["calls"] == len(s["trace"]), "Figure 13: direct solver-call count")
        require(close(s["error"], min(s["trace"])) and close(s["error"], abs(s["E"] / pb["target"] - 1)),
                "Figure 13: direct response error")
    require(pc["calls"] == len(pc["trace"]) and pc["n_init"] <= pc["calls"], "Figure 13: surrogate count")
    require(pd["check_calls"] == sum(len(t["candidates"]) for t in pd["targets"]), "Figure 13: conditional checks")
    for t in pd["targets"]:
        require(t["n_met"] == sum(c["met"] for c in t["candidates"]), "Figure 13: conditional matches")
        require(0 <= t["n_distinct"] <= t["n_met"], "Figure 13: distinct count")
        for c in t["candidates"]:
            require(close(c["error"], abs(c["E"] / t["target"] - 1)), "Figure 13: candidate error")
            require(c["met"] == (c["error"] <= pd["tolerance"]), "Figure 13: acceptance rule")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=ROOT / "results/archived")
    p.add_argument("--skip-manifest", action="store_true", help="use only while intentionally preparing a new release")
    args = p.parse_args()
    for n in FIGURES:
        path = ROOT / "figures" / f"figure{n}.ipynb"
        nb = json.loads(path.read_text())
        require(nb["nbformat"] == 4, f"Figure {n}: notebook format")
        for i, cell in enumerate(nb["cells"]):
            require(not cell.get("attachments"), f"Figure {n}: embedded attachment")
            text = "".join(cell["source"])
            require(not re.search(r"attachment:|data:image|/Users/|/home/|## instructions|## diagram design|papaer|as in the example|template above", text, re.I),
                    f"Figure {n}: private path or drafting content in cell {i}")
            if cell["cell_type"] == "code":
                require(not cell["outputs"] and cell["execution_count"] is None, f"Figure {n}: saved execution content")
                compile(text, str(path), "exec")
    for path in (ROOT / "scripts").glob("*.py"):
        ast.parse(path.read_text())
    scientific_checks(args.data)
    if not args.skip_manifest:
        manifest = json.loads((ROOT / "results/file_manifest.json").read_text())
        for record in manifest["files"]:
            path = ROOT / record["path"]
            require(path.exists(), f"Missing: {record['path']}")
            require(path.stat().st_size == record["bytes"], f"Size changed: {record['path']}")
            require(hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"], f"Checksum changed: {record['path']}")
        print(f"Integrity verified for {len(manifest['files'])} files.")
    for path in (ROOT / "results").rglob("*.npz"):
        with zipfile.ZipFile(path) as z:
            require(z.testzip() is None, f"Corrupt NPZ: {path.name}")
    print("PASS: notebook hygiene, syntax, graph connectivity, curve errors, candidate accounting and solver-call counts.")


if __name__ == "__main__":
    main()

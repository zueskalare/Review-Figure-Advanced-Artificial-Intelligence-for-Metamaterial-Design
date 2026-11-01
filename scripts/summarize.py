#!/usr/bin/env python3
"""Summarize archived numerical evidence used in the figures and Section 10.1."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def summarize(base):
    def read(n, name):
        return json.loads((base / f"fig{n}_items" / name).read_text())
    ref, search, check = [read(2, f"{n}.json") for n in ("reference", "search", "check")]
    pc, pd = read(12, "panel_c.json"), read(12, "panel_d.json")
    direct, surrogate, conditional = [read(13, f"panel_{s}.json") for s in "bcd"]
    a10, b10, c10 = [read(10, f"panel_{s}.json") for s in "abc"]
    return {
        "scope": "Synthetic illustrations, not experimental measurements or a matched-budget ranking.",
        "figure_2": {"reference_regions": len(ref["topologies"]), "search_regions_reached": search["regions_found"],
                     "attempts": len(check["candidates"]), "accepted": sum(c["accepted"] for c in check["candidates"]),
                     "distinct_groups": len(check["groups"]), "reference_coverage": check["cover_fraction"]},
        "figure_10": {"units": "MPa for stress; mm for radius", "data_kind": "virtual tests",
                      "initial_radius_mm": a10["r1_mm"], "discrepancies": b10["errors"],
                      "virtual_repeats": b10["n"], "feedback_designs": len(c10["cycles"])},
        "figure_12": {"reached": pc["reached"], "distinct": pc["n_distinct"],
                      "valid_share_of_attempts": pd["validity"]["share"],
                      "target_match_share_of_checked": pd["target_error"]["within_tolerance_share"],
                      "reference_coverage": pd["coverage"]["share"], "experimental_measurements": 0},
        "figure_13": {"tolerance": direct["tolerance"], "direct_target": direct["target"],
                      "direct_calls_per_start": [s["calls"] for s in direct["starts"]],
                      "direct_errors": [s["error"] for s in direct["starts"]],
                      "surrogate_initial_labels": surrogate["n_init"], "surrogate_total_calls": surrogate["calls"],
                      "surrogate_best_error": min(surrogate["trace"]),
                      "conditional_training_labels": conditional["data_labels"],
                      "conditional_verification_calls": conditional["check_calls"],
                      "conditional_targets": [{"target": t["target"], "attempts": len(t["candidates"]),
                                               "matched": t["n_met"], "distinct": t["n_distinct"]}
                                              for t in conditional["targets"]]}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=ROOT / "results" / "archived")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    text = json.dumps(summarize(args.input), indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()

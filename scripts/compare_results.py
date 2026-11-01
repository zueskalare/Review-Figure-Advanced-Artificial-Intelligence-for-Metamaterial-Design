#!/usr/bin/env python3
"""Compare recomputed scientific records with the preserved manuscript outputs."""
import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = (2, 4, 6, 10, 12, 13)


def compare(old, new, path, differences, stats, rtol, atol):
    if isinstance(old, dict):
        if not isinstance(new, dict) or set(old) != set(new):
            differences.append(path + ": keys differ")
            return
        for k in old:
            if k in {"label_seconds", "train_seconds"} or (path.endswith("panel_d.json") and k == "cost"):
                continue
            compare(old[k], new[k], path + "/" + k, differences, stats, rtol, atol)
    elif isinstance(old, list):
        if not isinstance(new, list) or len(old) != len(new):
            differences.append(path + ": array lengths differ")
            return
        for i, (a,b) in enumerate(zip(old,new)):
            compare(a,b,f"{path}/{i}",differences,stats,rtol,atol)
    elif isinstance(old, (int,float)) and not isinstance(old,bool):
        stats["numeric_values"] += 1
        if not isinstance(new, (int,float)) or not math.isclose(old,new,rel_tol=rtol,abs_tol=atol):
            differences.append(f"{path}: {old!r} != {new!r}")
        elif math.isfinite(old) and math.isfinite(new):
            stats["max_absolute_difference"] = max(stats["max_absolute_difference"], abs(old-new))
    elif old != new:
        differences.append(path + ": values differ")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=ROOT/"outputs")
    p.add_argument("--figures",nargs="+",type=int,choices=FIGURES,default=list(FIGURES))
    p.add_argument("--rtol",type=float,default=1e-6)
    p.add_argument("--atol",type=float,default=1e-8)
    p.add_argument("--arrays",action="store_true",help="also compare NumPy library/model files; requires NumPy")
    p.add_argument("--report",type=Path)
    args=p.parse_args()
    results=[]
    for n in args.figures:
        archive=ROOT/"results/archived"/f"fig{n}_items"
        current=args.input/f"fig{n}_items"
        diffs=[]; stats={"numeric_values":0,"max_absolute_difference":0.0}; files=[]
        for source in sorted(archive.glob("*.json")):
            if source.name=="icons.json" or "equations" in source.name:
                continue
            dest=current/source.name
            files.append(source.name)
            if not dest.exists():
                diffs.append("Missing "+source.name)
            else:
                compare(json.loads(source.read_text()),json.loads(dest.read_text()),source.name,diffs,stats,args.rtol,args.atol)
        for source in sorted(archive.glob("*.csv")):
            files.append(source.name);dest=current/source.name
            if not dest.exists() or source.read_text()!=dest.read_text():
                diffs.append(source.name+": table differs or is missing")
        if args.arrays:
            import numpy as np
            for source in sorted([*archive.glob("*.npy"),*archive.glob("*.npz")]):
                files.append(source.name);dest=current/source.name
                if not dest.exists():
                    diffs.append("Missing "+source.name);continue
                if source.suffix==".npy":
                    a,b=np.load(source,allow_pickle=False),np.load(dest,allow_pickle=False)
                    if a.shape!=b.shape or not np.allclose(a,b,rtol=args.rtol,atol=args.atol):
                        diffs.append(source.name+": arrays differ")
                else:
                    with np.load(source,allow_pickle=False) as a,np.load(dest,allow_pickle=False) as b:
                        if set(a.files)!=set(b.files):
                            diffs.append(source.name+": array names differ");continue
                        for k in a.files:
                            if a[k].shape!=b[k].shape or not np.allclose(a[k],b[k],rtol=args.rtol,atol=args.atol):
                                diffs.append(source.name+"/"+k+": arrays differ")
        result={"figure":n,"status":"passed" if not diffs else "different","files":files,**stats,
                "difference_count":len(diffs),"first_differences":diffs[:20]}
        results.append(result)
        print(f"Figure {n}: {result['status']}; {len(files)} records, {len(diffs)} differences")
    report={"relative_tolerance":args.rtol,"absolute_tolerance":args.atol,"timing_fields_excluded":True,"results":results}
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(report,indent=2)+"\n")
    if any(r["status"]!="passed" for r in results):
        raise SystemExit(1)


if __name__=="__main__":
    main()

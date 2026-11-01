#!/usr/bin/env python3
"""Run publication notebooks in isolated processes, preserving archived results."""
import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
FIGURES = (2, 4, 6, 10, 12, 13)


def worker(number, mode, output):
    archive = ROOT / "results" / "archived" / f"fig{number}_items"
    dest = output / f"fig{number}_items"
    dest.mkdir(parents=True, exist_ok=True)
    if mode == "assemble":
        shutil.copytree(archive, dest, dirs_exist_ok=True)
    elif (archive / "icons.json").exists():
        shutil.copyfile(archive / "icons.json", dest / "icons.json")
    os.environ["METAMATERIAL_OUTPUT_ROOT"] = str(output)
    os.environ.setdefault("MPLBACKEND", "Agg")
    os.environ.setdefault("MPLCONFIGDIR", str(output / ".matplotlib"))
    os.environ.setdefault("JAX_PLATFORMS", "cpu")
    os.chdir(ROOT / "figures")
    sys.path.insert(0, str(ROOT / "figures" / "build"))
    import matplotlib.pyplot as plt
    plt.show = lambda *args, **kwargs: plt.close("all")
    notebook = json.loads((ROOT / "figures" / f"figure{number}.ipynb").read_text())
    namespace = {"__name__": "__main__"}
    start = time.perf_counter()
    report = {"figure": number, "mode": mode, "python": sys.version.split()[0], "status": "running"}
    report["packages"] = {}
    for name in ("numpy", "scipy", "jax", "jaxlib", "jax-fem", "petsc4py", "pyvista", "matplotlib", "pillow"):
        try:
            report["packages"][name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            pass
    try:
        for index, cell in enumerate(notebook["cells"]):
            if cell["cell_type"] != "code":
                continue
            tag = cell["metadata"]["tags"][0]
            if mode == "compute" and tag == "assembly":
                continue
            if mode == "assemble" and tag not in ("setup", "assembly"):
                continue
            print(f"Figure {number}: cell {index} ({tag})", flush=True)
            exec(compile("".join(cell["source"]), f"figure{number}.ipynb:cell{index}", "exec"), namespace)
            plt.close("all")
        report["status"] = "passed"
    except BaseException as exc:
        report["status"] = "failed"
        report["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        report["seconds"] = round(time.perf_counter() - start, 3)
        (output / f"figure{number}_{mode}_run.json").write_text(json.dumps(report, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", nargs="+", type=int, choices=FIGURES, default=list(FIGURES))
    parser.add_argument("--mode", choices=("compute", "assemble"), default="compute",
                        help="compute regenerates data; assemble builds editable slides from archived data")
    parser.add_argument("--output", type=Path, help="default: outputs for computation, outputs/assembly for assembly")
    parser.add_argument("--worker", type=int, choices=FIGURES, help=argparse.SUPPRESS)
    args = parser.parse_args()
    default_output = ROOT / "outputs" / "assembly" if args.mode == "assemble" else ROOT / "outputs"
    output = (args.output or default_output).resolve()
    protected = [ROOT / name for name in ("results", "figures", "scripts", "docs", "environment", "licenses", ".git")]
    if output == ROOT or any(output == p or p in output.parents for p in protected):
        parser.error("Output must be a separate directory, outside the archived data and source folders.")
    output.mkdir(parents=True, exist_ok=True)
    if args.worker:
        worker(args.worker, args.mode, output)
        return
    failed = []
    for number in args.figures:
        log = output / f"figure{number}_{args.mode}.log"
        print(f"Running Figure {number} ({args.mode}); log: {log.name}", flush=True)
        with log.open("w") as stream:
            completed = subprocess.run([sys.executable, "-u", str(Path(__file__).resolve()), "--worker", str(number),
                                        "--mode", args.mode, "--output", str(output)], stdout=stream, stderr=subprocess.STDOUT)
        if completed.returncode:
            failed.append(number)
            print(f"Figure {number} FAILED:\n" + "\n".join(log.read_text().splitlines()[-15:]), flush=True)
        else:
            print(f"Figure {number} completed.", flush=True)
    if failed:
        raise SystemExit(f"Failed figures: {failed}; inspect the logs in {output}")


if __name__ == "__main__":
    main()

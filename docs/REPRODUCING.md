# Reproducing the computations

## Environment

Use `environment.yml` to create a CPU environment with Python 3.12, JAX, real-valued PETSc, MUMPS, JAX-FEM, PyVista/VTK and plotting packages. The tested package versions are recorded in `environment/tested_versions.json`. The JAX-FEM dependency is pinned to revision `79664366b6a0c183047a398eec490a62a6b726f1`; its Python source files match the installed source used for verification. A version label alone would not identify this solver revision.

```bash
conda env create -f environment.yml
conda activate metamaterial-review
python scripts/check_environment.py
```

Verification was performed on macOS with Apple silicon using the existing environment. A fresh installation of the complete Conda recipe and execution on Linux or Windows have not been tested. Compiled package availability may vary by platform. Figures 2 and 10 require a PETSc build with MUMPS. PETSc/MPI must be allowed to initialize the local runtime. No distributed job or GPU is required.

VTK renders off screen. On a Linux system without a display, an EGL/OSMesa-capable VTK build or a virtual display may be needed. Arial is used when available; the editable assembly falls back to DejaVu Sans. Font fallback can change text widths, so inspect slides before publication.

## Run a figure

From the repository root:

```bash
python scripts/reproduce.py --figures 13
python scripts/reproduce.py --figures 2 4 6 10 12 13 --output outputs/full
```

The full settings, including random seeds, are in the notebook code. Each selected figure runs in its own process, preventing JAX's precision settings or notebook variables from carrying over to another figure. The command creates a log and a JSON execution report for every figure. It returns a nonzero exit status if any figure fails. It never writes into `results/`.

For interactive use, start Jupyter from `figures/` and select the environment's Python kernel. Run the scientific cells in order. The final assembly cell is optional and requires the generated assets, plus `icons.json` for Figures 10, 12 and 13. The command-line runner supplies the bundled icon data automatically; for manual execution, copy that file from the corresponding archived results folder into the output folder first.

Figure 10 is the most expensive run: it assembles three-dimensional voxel systems and repeats failure analyses. Timing depends on hardware, solver libraries and rendering. Verification timings are recorded in `results/verification.json`; they are not comparative performance measurements. Fixed seeds do not guarantee bitwise agreement across JAX versions or CPU backends.

## Inspect and compare outputs

```bash
python scripts/validate.py
python scripts/summarize.py
python scripts/validate.py --data outputs/full
python scripts/summarize.py --input outputs/full
python scripts/compare_results.py --input outputs/full
```

Validation checks notebook cleanliness and syntax, archived file checksums, graph connectivity, response-error formulas, candidate accounting and solver-call counts. Comparison checks numeric JSON outputs against the archived records, excludes timing fields and reports differing array values. It does not require rendered images or slide binaries to be byte-identical.

The archived files are the original available output records. Additional training arrays, checkpoints and candidate records are exported on rerun and released under `results/supplemental/`. Their generation and comparison are documented separately so they are not mistaken for previously archived files.

## Editable slide assembly

To assemble editable PowerPoint bridge files from the archived numerical results and image assets, without recomputing the scientific examples:

```bash
python scripts/reproduce.py --figures 2 4 6 10 12 13 --mode assemble --output outputs/assembly
```

The bridge contains editable shapes and text. Mathematical equations are listed separately in `figureN_equations.json`; they are inserted as native equations by the optional macOS Keynote helper. The bridge alone is not the finished publication figure. Final rendered previews are provided in `figures/previews/`.

On macOS with Keynote and Accessibility/Automation permission, this optional command creates a `.key` file and preview for one bridge:

```bash
python figures/build/keynote_equations.py   outputs/assembly/fig13_items/figure13_native.pptx   outputs/assembly/fig13_items/figure13_equations.json   outputs/assembly/fig13_items/preview
```

The Keynote helper recreates the matching `.key` file at the output location. Use a separate output directory for any hand-edited slides. Keynote is not required for the numerical computations or for inspecting released data. Native Keynote equation insertion was not rerun as part of repository verification.

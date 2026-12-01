# Advanced Artificial Intelligence for Metamaterial Design: From Generative Latent Models to Agentic Co-Design

Code and generated data accompanying the illustrative computations in **Figures 2, 4, 6, 10, 12 and 13**, including the computational examples discussed in **Section 10.1, “Choosing and combining AI methods.”** The manuscript version used to prepare this repository is `Review AI Metamaterials _10282026.docx`. The repository also holds the literature evidence files behind Tables 5–7 and Supplementary Note 1.

These are constructed numerical examples. **No new experimental data were generated.** In Figure 10, names such as `measured`, `printed`, `CT` and `as_built` refer to simulated process deviations and virtual tests. The workflows in Figure 13 illustrate distinct computational operations; their traces do not establish an empirical ranking or a numerical break-even point.

![Figure 13 workflow considerations](figures/previews/figure13.jpeg)

## Start here

Inspect the released results and check their internal consistency with Python 3.12 or newer; neither command needs the numerical environment:

```bash
python scripts/validate.py
python scripts/summarize.py
```

For computation, create the environment and run the notebooks through the command-line runner:

```bash
conda env create -f environment.yml
conda activate metamaterial-review
python scripts/check_environment.py
python scripts/reproduce.py --figures 4 6 12 13 2 10
```

The runner executes each figure in a separate process. Results and logs go to `outputs/`, leaving the archived results untouched. Individual figures can be selected, for example `python scripts/reproduce.py --figures 13`. Each notebook can also be opened from the `figures/` directory and run in order. See [reproduction instructions](docs/REPRODUCING.md) for dependencies, platform constraints, timing and optional editable slide assembly.

## Manuscript-to-code map

| Manuscript item | Notebook | Released numerical records | What is implemented |
| --- | --- | --- | --- |
| Figure 2 | [figure2.ipynb](figures/figure2.ipynb) | [fig2_items](results/archived/fig2_items) | Lattice stiffness, feasible reference set, multistart search, conditional VAE, direct inverse model, independent checks, duplicate grouping and coverage |
| Figure 4 | [figure4.ipynb](figures/figure4.ipynb) | [fig4_items](results/archived/fig4_items) | Truss graph and synthetic specimen geometry; the workflow diagram is conceptual |
| Figure 6 | [figure6.ipynb](figures/figure6.ipynb) | [fig6_items](results/archived/fig6_items) | Synthetic cell library, trained VAE, latent operations and library substitution; solid fraction is a stand-in response |
| Figure 10 | [figure10.ipynb](figures/figure10.ipynb) | [fig10_items](results/archived/fig10_items) | Process perturbations, brittle-strut failure, curve discrepancies, virtual repeats and feedback |
| Figure 12 | [figure12.ipynb](figures/figure12.ipynb) | [fig12_items](results/archived/fig12_items) | Family grouping, duplicate overlap, candidate accounting, stiffness checks, selection and separate outcome metrics |
| Figure 13 | [figure13.ipynb](figures/figure13.ipynb) | [fig13_items](results/archived/fig13_items) | Direct optimization, surrogate-assisted search and reusable conditional proposals |
| Section 10.1 | [summarize.py](scripts/summarize.py) | [section_10_1_summary.json](results/section_10_1_summary.json) | Reports the supporting counts and traces, with separate budgets and denominators |

Section 10.1 also refers to the conceptual overview in Figure 14 and to literature evidence in Tables 6–7. This repository covers the six figures named in the data-availability declaration and records, in [literature_evidence](literature_evidence/), where each entry of Tables 5–7 is supported in its source; it does not reproduce the cited studies or treat the overview as another benchmark. See [the scope map](docs/MANUSCRIPT_MAP.md).

## Contents

- `figures/`: clean notebooks, final figure previews and optional slide assembly helpers.
- `results/archived/`: preserved numerical outputs, model files and rendering assets from the manuscript computations.
- `results/supplemental/`: additional machine-readable exports from the verification rerun, identified separately from the archived results.
- `results/file_manifest.json`: SHA-256 checksums for the distributed files.
- `literature_evidence/`: metadata for the cited references and the coded entries of Tables 5–7 with their source locations.
- `supporting_information/`: the Supporting Information document and Supplementary Figure 1.
- `citation_style/`: the citation style file used for the reference list of the revised manuscript.
- `scripts/`: execution, validation, summary and comparison utilities.
- `environment.yml` and `environment/tested_versions.json`: installation recipe and the environment used for verification.
- `docs/`: data dictionary, methodological scope, reproduction and release instructions.

The notebooks contain no embedded reference images or saved execution outputs. All synthetic libraries are generated locally; no external scientific dataset or model download is required. Small icon assets are bundled with their attribution.

## Citation and release

Use [CITATION.cff](CITATION.cff) for the manuscript author list and repository citation metadata. The repository URL and the archive DOI will be added after publication. Follow [the release instructions](docs/RELEASING.md) to connect the final GitHub release to its archived version and update the manuscript declaration.

## Licensing

Licensing for the authors’ code, generated data and figures is **undecided**. No project-wide license has been assigned. The bundled Tabler icons retain their MIT license; external numerical packages retain their own licenses. See [third-party notices](THIRD_PARTY_NOTICES.md).

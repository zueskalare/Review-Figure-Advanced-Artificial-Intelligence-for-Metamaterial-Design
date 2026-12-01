# Data dictionary

All arrays and tables under `results/` are synthetic computational data. The literature evidence files are described at the end of this page. JSON files use explicit field names; NumPy files load with `numpy.load(path, allow_pickle=False)`. Coordinates and response normalization follow the notebook parameters. Supplemental files are exports from the verification rerun; archived files are retained from the original available computations.

| Figure | Archived files | Contents and units |
| --- | --- | --- |
| 2 | `reference.json` | Radius bounds in cell edges, normalized target stiffness, tolerance, representative designs, region contours and solve count |
| 2 | `learned.json`, `search.json` | Learned proposal support, inverse-regressor result, optimization paths and reached region IDs |
| 2 | `check.json` | All 20 checked candidates, acceptance, errors, duplicate groups and reference coverage; 120 proposal-map samples |
| 2 | `schematic.json` | Display-space contours and paths constrained by numerical summary shares; not physical design coordinates |
| 4 | `truss_nodes.csv`, `truss_edges.csv` | `x,y,z` coordinates in a unit cube and zero-based integer `i,j` edge indices |
| 4 | `measured_specimen.vtp` | Synthetic perturbed specimen mesh; the historical filename does not denote experimental measurement |
| 6 | `library.npy` | Float32 binary occupancy array, shape `(4000, 32, 32)` |
| 6 | `vae_params.npz` | Arrays `arr_0`–`arr_11`: alternating weight matrix and bias for six dense layers in encoder/decoder order |
| 6 | `latent_a.json`, `latent_b.json` | Two-dimensional projected codes for figure assembly, not the full eight-dimensional latent vectors |
| 10 | `panel_a.json` | Strain grid, target/predicted/virtual-test stress curves, radius scan, failure events, process and material settings |
| 10 | `panel_b.json` | Six virtual repeats, unnoised event-curve peaks, moduli, sampled noisy curves and normalized discrepancies |
| 10 | `panel_c.json` | Virtual validation summary and three feedback designs, each with two virtual repeats |
| 12 | `panel_a.json` | Nine family labels, symmetry-aware overlap matrix and split-leakage summaries |
| 12 | `panel_c.json` | Attempted/valid/checked/matched/selected/measured counts, exclusion counts, target and selection criteria |
| 12 | `panel_d.json` | Validity denominator, checked errors, distinct count, 300-cell reference coverage and recorded wall times |
| 13 | `panel_b.json`, `panel_c.json` | Direct and surrogate-assisted search traces, target errors, best widths and solver calls including initial labels |
| 13 | `panel_d.json` | Three targets, 16 candidates per target, checked errors, matches, distinctness and training/check budgets |

Rendering PNGs and final JPEG previews are derived visualizations. `icons.json` and SVGs in `icons/` are Tabler icon assets under their separate license. `figureN_equations.json` describes LaTeX and layout coordinates for optional assembly; it is not numerical result data.

## Additional exports

| Figure | Supplemental files | Purpose |
| --- | --- | --- |
| 2 | `reference_grid.npz`, `training_data.npz`, `trained_models.json` | Solved/interpolated stiffness grids, feasible masks, library radii/labels, proposal draws and trained model parameters with condition normalization |
| 6 | `encoded_library.npz`, `library_recipes.json` | Full latent vectors, projection basis and generative recipes |
| 6 | `latent_operations.npz`, `library_substitution.npz` | Latent search path, predictor weights, prior/interpolation codes, raw decode and chosen library match |
| 10 | `*_geometry.npz`, `*_events.json`, `repeat_events.json` | Strut endpoints, nodal/radius/process parameters and unnoised virtual failure histories; internal lengths are cell-edge units (multiply by 5 for mm). A NaN in `gap` means that strut has no break gap |
| 12 | `split_records.npz` | Nine 40³ occupancy grids, full-precision overlaps and all 2,000 random split permutations (columns 0–2 train, 3–5 validation, 6–8 test), with grouped partitions |
| 12 | `campaign_records.json`, `campaign_geometry.npz` | One record for each of 3,000 attempts, stage/exclusion reason, design parameters and available occupancy arrays keyed by attempt ID |
| 12 | `reference_designs.json`, `reference_data.npz`, `campaign_cost.json` | 300 valid reference geometries and labels, surrogate features/coefficients and solver-call/time accounting |
| 13 | `surrogate_data.npz`, `surrogate_acquisitions.json` | Initial and acquired width/response pairs and acquisition records |
| 13 | `conditional_training.npz`, `conditional_model.json` | Training widths/labels, conditioning statistics and VAE weights |

Figure 12 occupancy arrays are continuous anti-aliased densities in `[0,1]`; validity and overlap use a 0.5 binary threshold. Row zero is the top of each pixel cell. Figure 13 `u` values are unit-box coordinates; physical normalized widths are `0.12*u`. Some archived coordinates and error arrays are rounded for plotting. Re-evaluating a rounded coordinate can change a pixel boundary or a threshold decision; retain full-precision supplemental arrays for new analyses.

## Literature evidence files

The CSV files in `literature_evidence/` are records about published studies. `reference_metadata.csv` has one row per cited reference: `reference_number`, `reference`, `publication_type`, `publication_year`, `application_domain` and `sections_citing`. The three `tableN_fields_with_sources.csv` files have one row per entry of Tables 5, 6 and 7: `table`, `reference_number`, `source_title`, `source_version_checked`, `table_field`, `coded_value`, `source_location` and `supporting_quote`. Page numbers in `source_location` count pages of the PDF of the version named in `source_version_checked`. See [the folder README](../literature_evidence/README.md) for the full column definitions.

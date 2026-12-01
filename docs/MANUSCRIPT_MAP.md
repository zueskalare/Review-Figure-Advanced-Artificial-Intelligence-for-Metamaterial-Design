# Relation to the manuscript

This map follows `Review AI Metamaterials _10282026.docx`, including its data-availability declaration and Section 10.1. The full manuscript and literature source files are not redistributed here. The Supporting Information is in `supporting_information/`.

## Figures 2, 4 and 6

Figure 2 computes normalized compressive stiffness for a frame-and-diagonal lattice with radii in cell-edge units. A group with radius below 0.04 is omitted; the maximum radius is 0.12. The target is `E_eff/E = 0.02` with 10% relative tolerance. The reference uses solved radius samples and interpolation in log stiffness. The smoothly drawn design maps are schematic: map position is not a quantitative radius coordinate. Acceptance is checked by the solver; coverage is evaluated against the specified interpolated reference set. It is not coverage of all possible lattices.

Figure 4 exports the truss node coordinates and zero-based edge list and renders a perturbed specimen. Its architecture, sampler and tool-coordination pathways are conceptual. No graph autoencoder, diffusion training, language-model call or autonomous hardware workflow is executed in this notebook.

Figure 6 trains an eight-dimensional VAE on a synthetic 4,000-cell library. Its learned property predictor estimates solid fraction from latent codes. The target is a solid fraction of 0.55, not a physical response. Library substitution is nearest-neighbor matching in pixel probability distance. The depicted response curves and solver-feedback pathways are schematic; the notebook does not run an electromagnetic or mechanical evaluator.

## Figures 10, 12 and 13

Figure 10 uses a 2 × 2 × 2 lattice with a 5 mm cell edge, simulated process deviations and sequential linear brittle failure. Nominal predictions use one material/platen model; virtual tests use altered geometry, material and boundary conditions. Stress is in MPa; stored `*_mm` radii are in mm and `eps` is dimensionless strain. Curve error is `||a-b||₂ / ||b||₂` on the common 161-point grid. Design agreement uses the target as denominator, prediction error uses the virtual measurement, and realized target error uses the target. The stored peak values come from the unnoised event curves; maxima of the resampled noisy curves can differ. No scan, printer, physical specimen or load-cell acquisition produced these data.

Figure 12 uses parent families and descendants to illustrate the effect of grouping on train/validation/test overlap. Its candidate campaign uses a 48 × 48 pixel plane-strain evaluator and a ridge surrogate. The checked-candidate success denominator differs from the attempted-candidate denominator. Coverage uses intersection-over-union ≥ 0.6 against 300 reference cells, whereas near-duplicate selection uses overlap > 0.75. The four selected outputs have not been fabricated or measured.

Figure 13 uses four strut-group widths in `[0, 0.12]`; groups below width 0.025 are omitted. A 48 × 48 pixel plane-strain evaluator returns normalized stiffness. Direct and surrogate-assisted searches target 0.08. A conditional VAE is trained on 500 labels and reused for targets 0.08, 0.13 and 0.20, with 16 independently checked proposals per target and a 5% target tolerance. Distinctness is defined by max-norm separation > 0.2 in the unit-box width coordinates. This geometric parameter criterion is specific to the illustration.

## Section 10.1

The section discusses choosing and combining prediction, search, generation and coordination based on task and resources. Figures 12 and 13 support its candidate-accounting and workflow examples. `scripts/summarize.py` produces `results/section_10_1_summary.json` directly from the archived records, making their denominators and budgets inspectable.

The section's comparisons of literature methods in Tables 6 and 7 remain literature assessments. Figure 14 is a conceptual overview of operations. Neither those tables nor the conceptual overview is an additional numerical benchmark implemented by this repository. No pooled ranking, universal selection rule or amortization break-even point is inferred from the released runs.

## Tables 5–7 and Supplementary Note 1

The files in `literature_evidence/` make these literature assessments checkable. For each entry of Tables 5, 6 and 7 they give the coded value, the version of the source that was read, the page, figure or table that supports it and a short supporting quotation. `reference_metadata.csv` lists the cited references with the publication type, year, application domain and citing sections from which Supplementary Tables 1–4 are computed. The sources themselves are not redistributed.

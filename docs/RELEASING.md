# Publishing the repository and archiving a manuscript version

The files are prepared locally. No GitHub repository or DOI has been created by this preparation step.

1. Confirm the author names in `CITATION.cff` and choose licenses for the code, data and figures. Licensing is currently undecided. Retain the third-party icon notice.
2. Create an empty GitHub repository. A suitable short name is `ai-metamaterial-design-review`. The full manuscript title remains in the README. Do not initialize the remote with another README.
3. From this repository directory (or the extracted ZIP directory), initialize a separate Git repository, commit and push the prepared files. The supplied local folder is already initialized; repeating `git init` is harmless. Set `YOUR-ACCOUNT` to the actual account or organization:

   ```bash
   git init -b main
   git add .
   git commit -m "Release illustrative metamaterial design computations"
   git remote add origin https://github.com/YOUR-ACCOUNT/ai-metamaterial-design-review.git
   git push -u origin main
   ```

4. Add the real `repository-code` URL to `CITATION.cff` and the README. Update metadata for the intended manuscript release, regenerate checksums with `python scripts/make_manifest.py`, then run `python scripts/validate.py` and commit those changes.
5. Connect the public repository to Zenodo, enable archiving for it and create a named GitHub release (for example `v1.0.0`). Zenodo creates an archive DOI for the release. Check the deposited files, author metadata and license choice. Use the **version-specific DOI** when citing the exact code/data snapshot used by the manuscript. See [GitHub's archiving instructions](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content).
6. Replace the two placeholders in the manuscript with the real repository URL and archived version DOI. If DOI metadata is added to the repository after the tagged snapshot, keep that bookkeeping change distinct from the already archived computational version. Reserve a DOI in advance if it must appear inside the exact deposited files.

The manuscript declaration is:

> The literature discussed is identified in the references. The code and generated data for the illustrative computations shown in Figures 2, 4, 6, 10, 12 and 13 and used in Section 10.1 are available at [repository URL] (archived at [DOI] for the version used in this manuscript). No new experimental data were generated.

Keep the archived records and verification report with the release. Do not replace their values with a new run without identifying the new version and reviewing the manuscript correspondence.

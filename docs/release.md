# GitHub release and Zenodo

Suggested repository name: `camels-gb-highflow`. The proposed results-inclusive release is `v1.1.0`. Before the DOI-bearing release, confirm the software creators and order in `CITATION.cff`, the code license, and the final tag. Use the same version in the citation metadata and release tag. The creator currently listed is the author identified in the executed notebook.

1. Push the repository to the intended GitHub account or organisation. A public repository is needed for the GitHub–Zenodo integration.
2. Connect and enable the repository in [Zenodo GitHub integration](https://zenodo.org/account/settings/github/) before publishing the DOI-bearing release.
3. Tag the exact verified commit, create the GitHub release, and check its source archive in the Zenodo software record. Add the final release version to `CITATION.cff` before making that release. The existing `v1.0.0` tag archives the software. Use the DOI assigned to `v1.1.0` to cite the results-inclusive release once it has been published.
4. Copy the version-specific DOI and verify that it resolves to the intended software release. Cite that DOI in the manuscript’s code availability statement, alongside the separate CAMELS-GB v2 dataset DOI.

The release includes the clean notebook, the original executed notebook and 30 publication figures, tables and audit files under `results/`. For the complete row-level outputs, deposit the original publication results ZIP separately and link its DOI when available. Push these extracted files using Git. The repository distribution ZIP itself should be kept outside the Git working tree.

[GitHub’s Zenodo integration guide](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content) · [Zenodo’s software citation metadata guide](https://help.zenodo.org/docs/vcs/describe-software/citation-file/)

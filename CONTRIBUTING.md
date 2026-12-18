# Contributing to the analysis

Keep the notebook as the runnable analysis source. Clear outputs and execution counts from the clean notebook before committing. Preserve the verified executed notebook as the original run record. Keep raw inputs, prediction files and generated results in a working directory outside the tracked source.

For a proposed analysis change, describe its effect on the targets, temporal and spatial splits, outage scenarios, or verification metrics as applicable. Run the pilot workflow and review the resulting audit files. When a change affects a reported estimate, rerun the affected publication cases and record the new implementation and input fingerprints with the results. Retain the previous release as the record of the earlier experiment.

For packaging-only changes, run `python scripts/verify_notebook.py` and check that notebook code-cell fingerprints still match the review record. See [release instructions](docs/release.md) for recording a software version and DOI.

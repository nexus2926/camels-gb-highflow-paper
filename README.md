# CAMELS-GB high-flow forecasting

Research software for estimating daily high-flow exceedance probabilities across Great Britain and evaluating forecast skill under catchment withholding and simulated discharge-gauge outages. The notebook implements the primary next-day 95th-percentile case, the two sensitivity cases, and 1-, 3- and 7-day simulated gaps.

## Repository layout

| Path | Contents |
|---|---|
| `notebooks/` | Clean research notebook for rerunning the analysis |
| `notebooks/executed/` | Original publication-run notebook with execution counts and inline outputs |
| `docs/` | Input data, execution, licensing and release instructions |
| `provenance/` | Publication settings, source and results checksums, and implementation fingerprints |
| `results/` | Publication figures, tables and audit summaries |
| `scripts/` | Source and bundled results verification, plus an independent numerical audit for the original ZIP |
| `.github/workflows/` | GitHub Actions source check |
| `requirements.txt` | Recorded numerical package versions |
| `CITATION.cff` | Software citation metadata |

## Run the analysis

Import the notebook into Kaggle. Use a CPU session. For online use, enable Internet and retain `AUTO_DOWNLOAD = True`. For attached input files, set `AUTO_DOWNLOAD = False` and set `DATA_ROOT` to the mounted CAMELS-GB v2 directory or ZIP described in the [data documentation](docs/data-and-execution.md). Set `RUN_MODE = "pilot"` for a first run. The shipped code retains the verified `publication` configuration from the completed experiment and can take several hours on CPU.

For local use, create a Python 3.13 environment and install `requirements.txt` and JupyterLab. Start JupyterLab from this repository and open the notebook. Set `OUTPUT_PARENT` to a writable working directory. See the [execution instructions](docs/data-and-execution.md).

## Verify and cite the software

Run `python scripts/verify_notebook.py` to check both notebooks, including the archived run checksum and code-cell equality. If you have the original results ZIP, run `python scripts/audit_results.py /path/to/results.zip --require-original-archive` to check the original archive and independently verify selected reported metrics and paired contrasts.

Run `python scripts/verify_results.py` to check the integrity of the 30 files bundled under `results/`. The full publication archive contains the 40 prediction and explanation-sample Parquet files needed for the numerical audit. Their paths and SHA-256 checksums are listed under `omitted_files` in `provenance/results_manifest.json`. Within that folder, `publication_outputs.csv` links to the manuscript and supplement files using paths relative to `results/`.

The original software release is archived at [Zenodo v1.0.0](https://doi.org/10.5281/zenodo.25380134). The proposed v1.1.0 release adds the publication figures, tables and audit summaries. Deposit the original full results ZIP separately if you are archiving the row-level outputs. The CAMELS-GB v2 dataset has its own citation. See [release and citation instructions](docs/release.md).

## Licensing

The code release requires approval of the software license and attribution by the rights holders. See the [licensing note](docs/licensing.md).

Contains data supplied by UK Centre for Ecology & Hydrology, British Geological Survey, Environment Agency, Natural Resources Wales and Scottish Environmental Protection Agency.

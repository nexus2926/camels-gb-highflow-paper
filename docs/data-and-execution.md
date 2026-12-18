# Data and execution

Use the [CAMELS-GB v2 data release](https://doi.org/10.5285/9a46d428-958f-4ac1-86eb-94eee70c0955) and cite its [data paper](https://doi.org/10.5194/essd-18-4345-2026).

Inputs from the source directory are the daily hydro-meteorological files under `Catchment_Timeseries/hydro-meteorological/daily/` and `Catchment_Attributes/camels_gb_v2_topographic_attributes.csv`. The loader accepts extracted CSVs and ZIPs with those CSV files as direct members. It reads gauge-specific dates and HadUK weather and discharge variables from the daily files and gauge locations and terrain variables from the topographic attributes. The publication run ingests the 671-gauge inventory before screening. Original source checksums are recorded by gauge in `provenance/input_checksums_sha256.json`.

## Local CPU setup

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt jupyterlab
python -m jupyterlab
```

Open the notebook and set `OUTPUT_PARENT` to an external output directory or to the ignored `outputs/` directory. When using attached inputs, point `DATA_ROOT` directly to the directory or ZIP. The first notebook cell can install absent analysis libraries if network access is enabled. Installing the listed requirements first supports execution with attached files and network access disabled.

- **Pilot** uses reduced input and fitting budgets to check the workflow.
- **Publication** uses five spatial folds, the primary case and the enabled sensitivity cases. The shipped settings and exact reference settings are documented in the notebook and publication configuration.
- **Resume** uses the notebook's checkpoint ZIP support. Continue with the same inputs, analysis settings and software environment.

The notebook generates results, predictions and output archives at runtime. The reference figures, tables and audit summaries are included under `results/`. The original publication results ZIP contains the out-of-sample prediction and explanation-sample Parquet files. The historical dates, coverage rules, probability calibration and sensitivity settings are documented in the notebook. The public dataset is distributed by its provider.

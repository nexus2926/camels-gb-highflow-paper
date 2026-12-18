# CAMELS-GB v2 daily high-flow study

    Run profile: PUBLICATION. Pilot estimates are for workflow checks only.
    Primary analysis: 95th historical discharge percentile, one-day horizon, three missing discharge days.
    Other horizons and thresholds in this run: q95_h1, q98_h1, q95_h3.
    All scientific outputs depend on the input release and saved configuration.

    ## Read the results
    - publication_outputs.csv maps the 12 PDF/CSV publication outputs to their research question.
    - audit/config.json records temporal windows, modeling settings and versions.
    - audit/spatial_splits.csv shows which records informed each seen/withheld fit.
    - audit/models_and_calibration.json records candidate scores, selected settings and operating thresholds.
    - audit/paired_intervals.csv uses positive values for losses (except fallback gain and the EBM-minus-XGB BSS contrast).
    - The full publication results archive contains out-of-sample forecasts and explanation samples in predictions/. In those files, p_* columns are probabilities and a_* are binary research alerts.
    - audit/source_checksums_sha256.json records the bytes used by each gauge ID and the topography file.
    - audit/event_examples.json identifies the events chosen by the fixed plotting rule.
    - Data are retrospective. Operational availability is approximated by explicit lag assumptions.
    - Event metrics apply to target days with a complete clean observation window. Simulated outage masks
      are paired counterfactuals ending at each issue's latest expected observation. The trajectory plot
      stitches issue-level counterfactuals and is not one real multi-day outage.
    - Within-episode recall uses retained scored days only. Onset recall uses observed first-exceedance days.
    - Forecasts at withheld catchments still use historical discharge for the event definition and local
      climatology. They can also use preceding discharge when the simulated feed is intact.
    - Intervals resample spatial blocks and common water years, conditional on fitted models. Hydrological
      subgroup and sensitivity analyses are descriptive. No operational warning or inundation is validated.
    - No noninferiority claim was tested because no acceptable loss was prespecified.

    ## Data citation
    Coxon et al. (2025), NERC EDS Environmental Information Data Centre.
    https://doi.org/10.5285/9a46d428-958f-4ac1-86eb-94eee70c0955
    Coxon et al. (2026), Earth System Science Data 18, 4345–4371.
    https://doi.org/10.5194/essd-18-4345-2026
    Contains data supplied by UK Centre for Ecology & Hydrology, British Geological Survey, Environment Agency, Natural Resources Wales and Scottish Environmental Protection Agency.
    Coastline (where shown): Natural Earth 1:50m public-domain vector data.
    
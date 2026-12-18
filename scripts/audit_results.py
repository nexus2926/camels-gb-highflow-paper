"""Recompute selected metrics and contrasts from a separately obtained results ZIP."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
CASES = {"q95_h1": 1, "q98_h1": 1, "q95_h3": 3}
DURATIONS = (1, 3, 7)
PAIR_KEYS = ["gauge_id", "issue_date", "target_date", "y", "onset", "rising", "climatology"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_metrics(frame, model, expected):
    y = frame["y"].to_numpy(dtype=float)
    p = frame[f"p_{model}"].to_numpy(dtype=float)
    alert = frame[f"a_{model}"].to_numpy(dtype=bool)
    positive = y.astype(bool)
    onset = frame["onset"].to_numpy(dtype=bool)
    brier = np.mean((p - y) ** 2)
    base_brier = np.mean((frame["climatology"].to_numpy(dtype=float) - y) ** 2)
    actual = {
        "n": len(y),
        "positive_days": positive.sum(),
        "onset_count": onset.sum(),
        "brier": brier,
        "brier_skill": 1 - brier / base_brier,
        "mean_forecast": p.mean(),
        "event_rate": y.mean(),
        "onset_day_recall": alert[onset].mean(),
        "false_alerts_per_100_nonevents": 100 * alert[~positive].mean(),
        "alert_precision": positive[alert].mean(),
    }
    for key, value in actual.items():
        require(np.isclose(value, expected[key], atol=2e-7, rtol=2e-7, equal_nan=True),
                f"{expected['case']} {expected['regime']} {model}: {key} has {value}, expected {expected[key]}")


def read_predictions(archive, case, regime, models, splits):
    columns = PAIR_KEYS + [f"{prefix}_{name}" for name in models for prefix in ("p", "a")]
    pieces = []
    for fold in range(1, 6):
        path = f"predictions/{case}_fold{fold}_{regime}.parquet"
        frame = pq.read_table(io.BytesIO(archive.read(path)), columns=columns).to_pandas()
        rows = splits[splits["fold"] == fold]
        require(rows["train_seen"].sum() == rows["train_unseen"].sum(), f"Donor count differs in fold {fold}")
        require(not (rows["train_unseen"] & rows["test_gauge"]).any(), f"Withheld fold {fold} contains target training gauges")
        distances = rows.loc[rows["train_unseen"], "minimum_target_gauge_km"]
        require(distances.ge(25).all(), f"Withheld fold {fold} violates its donor buffer")
        gauges = set(rows.loc[rows["test_gauge"], "gauge_id"])
        require(set(frame["gauge_id"]) == gauges, f"Unexpected test gauges in {path}")
        require((frame["target_date"] - frame["issue_date"]).dt.days.eq(CASES[case]).all(),
                f"Incorrect forecast horizon in {path}")
        require(frame["issue_date"].min() >= pd.Timestamp("2015-10-01")
                and frame["target_date"].max() <= pd.Timestamp("2022-09-30"),
                f"Prediction outside the held-forward window in {path}")
        pieces.append(frame)
    pooled = pd.concat(pieces, ignore_index=True)
    require(not pooled.duplicated(["gauge_id", "issue_date"]).any(), f"Duplicate test rows: {case} {regime}")
    return pooled


def verify_contrasts(case, seen, unseen, intervals):
    require(seen[PAIR_KEYS].equals(unseen[PAIR_KEYS]), f"Regimes are not paired for {case}")
    observed = seen["y"].to_numpy(dtype=float)

    def errors(frame, model):
        return (frame[f"p_{model}"].to_numpy(dtype=float) - observed) ** 2

    reference = (seen["climatology"].to_numpy(dtype=float) - observed) ** 2
    all_rows = np.ones(len(seen), dtype=bool)

    def check(name, days, stratum, delta, mask):
        row = intervals.loc[(intervals["case"] == case) & (intervals["contrast"] == name)
                            & (intervals["outage_days"] == days) & (intervals["stratum"] == stratum)]
        require(len(row) == 1, f"Expected exactly one interval row for {case}/{name}/{days}/{stratum}")
        estimate = delta[mask].sum() / reference[mask].sum()
        require(np.isclose(estimate, row.iloc[0]["estimate"], atol=2e-8),
                f"Paired contrast mismatch for {case}/{name}/{days}/{stratum}")

    check("ebm_minus_xgb_bss", 0, "all", errors(seen, "xgboost") - errors(seen, "ebm_additive"), all_rows)
    check("transfer_ebm_loss", 0, "all", errors(unseen, "ebm_additive") - errors(seen, "ebm_additive"), all_rows)
    for days in DURATIONS:
        masked = f"aware_ebm_d{days}"
        seen_loss = errors(seen, masked) - errors(seen, "aware_ebm")
        unseen_loss = errors(unseen, masked) - errors(unseen, "aware_ebm")
        for stratum, mask in (("all", all_rows), ("rising", seen["rising"].to_numpy())):
            check("outage_loss_seen", days, stratum, seen_loss, mask)
            check("outage_loss_unseen", days, stratum, unseen_loss, mask)
            check("extra_outage_loss_under_transfer", days, stratum, unseen_loss - seen_loss, mask)


def audit(archive_path, require_original):
    provenance = json.loads((ROOT / "provenance/implementation.json").read_text(encoding="utf-8"))
    if require_original:
        with archive_path.open("rb") as stream:
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
        expected = provenance["reference_artifact_sha256"]["Abhishek_Salian_CAMELS_GB_HighFlow.zip"]
        require(checksum == expected, "The ZIP checksum differs from the original publication archive.")
    with zipfile.ZipFile(archive_path) as archive:
        def read_csv(name):
            return pd.read_csv(io.BytesIO(archive.read(f"audit/{name}.csv")))

        config = json.loads(archive.read("audit/config.json"))
        require(config["implementation_sha256"] == provenance["published_analysis_implementation_id"],
                "Results and notebook implementation IDs differ.")
        require(config["mode"] == "publication", "The audit expects publication-mode predictions.")
        scores, outages = read_csv("forecast_scores"), read_csv("outage_scores")
        splits, intervals = read_csv("spatial_splits"), read_csv("paired_intervals")
        models = [*scores["model"].unique(), "aware_ebm", "meteorology_ebm"]
        models.extend(f"aware_ebm_d{days}" for days in DURATIONS)
        for case in CASES:
            by_regime = {}
            for regime in ("seen", "unseen"):
                frame = read_predictions(archive, case, regime, models, splits)
                by_regime[regime] = frame
                for expected in scores.loc[scores["case"].eq(case) & scores["regime"].eq(regime)].to_dict("records"):
                    verify_metrics(frame, expected["model"], expected)
                for expected in outages.loc[outages["case"].eq(case) & outages["regime"].eq(regime)].to_dict("records"):
                    selections = {"all": slice(None), "rising": frame["rising"], "other": ~frame["rising"]}
                    strategies = {"intact_aware_ebm": "aware_ebm",
                                  "masked_aware_ebm": f"aware_ebm_d{expected['outage_days']}",
                                  "meteorology_only": "meteorology_ebm"}
                    verify_metrics(frame.loc[selections[expected["stratum"]]],
                                   strategies[expected["strategy"]], expected)
            verify_contrasts(case, by_regime["seen"], by_regime["unseen"], intervals)
            seen = by_regime["seen"]
            print(f"{case}: verified {len(seen):,} paired dates across {seen.gauge_id.nunique()} gauges.")
        inventory = pd.read_csv(io.BytesIO(archive.read("publication_outputs.csv")))
        combinations = inventory.groupby(["question", "placement", "type"]).size()
        require(len(inventory) == 12 and combinations.eq(1).all(), "Expected 12 unique publication outputs.")
        require(set(inventory["path"]).issubset(archive.namelist()), "An output listed in the manifest is missing.")
        require(archive.testzip() is None, "A ZIP member failed its integrity check.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="External publication results ZIP")
    parser.add_argument("--require-original-archive", action="store_true", help="Require the reference ZIP checksum")
    options = parser.parse_args()
    audit(options.archive, options.require_original_archive)

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


NUMERIC_COLUMNS = [
    "time_seconds",
    "heart_rate_bpm",
    "pulse_rate_bpm",
    "respiratory_rate_bpm",
    "spo2_percent",
]
VITAL_COLUMNS = [
    "heart_rate_bpm",
    "pulse_rate_bpm",
    "respiratory_rate_bpm",
    "spo2_percent",
]


def clean_vitals(input_path: Path) -> pd.DataFrame:
    """Load and clean one BIDMC vital-signs CSV file."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")

    df = pd.read_csv(input_path)
    df.columns = df.columns.str.strip().str.lower()

    required_columns = {"patient_id", *NUMERIC_COLUMNS}
    missing_columns = sorted(required_columns.difference(df.columns))
    if missing_columns:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing_columns)
        )

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.drop_duplicates(subset=["patient_id", "time_seconds"]).sort_values(
        ["patient_id", "time_seconds"],
        kind="stable",
    )
    df = df[df["time_seconds"].ge(0)].reset_index(drop=True)

    df.loc[
        df["heart_rate_bpm"].lt(30) | df["heart_rate_bpm"].gt(220),
        "heart_rate_bpm",
    ] = np.nan
    df.loc[
        df["pulse_rate_bpm"].lt(30) | df["pulse_rate_bpm"].gt(220),
        "pulse_rate_bpm",
    ] = np.nan
    df.loc[
        df["respiratory_rate_bpm"].le(2)
        | df["respiratory_rate_bpm"].gt(60),
        "respiratory_rate_bpm",
    ] = np.nan
    df.loc[
        df["spo2_percent"].lt(50) | df["spo2_percent"].gt(100),
        "spo2_percent",
    ] = np.nan

    df[VITAL_COLUMNS] = df.groupby("patient_id", sort=False)[VITAL_COLUMNS].transform(
        lambda group: group.interpolate(method="linear", limit_direction="both")
    )
    return df


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Clean and standardize BIDMC vital-sign data."
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=Path("bidmc_vitals.csv"),
        help="Input CSV (default: bidmc_vitals.csv)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("bidmc_vitals_cleaned.csv"),
        help="Output CSV (default: bidmc_vitals_cleaned.csv)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        df = clean_vitals(args.input)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(f"Error: {exc}") from exc
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    print(
        f"Cleaned dataset saved: {df.shape[0]} rows, "
        f"{df.shape[1]} columns."
    )


if __name__ == "__main__":
    main()

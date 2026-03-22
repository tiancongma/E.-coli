"""
Extract CA air quality data for ZIP code 92121 for specific years.
"""

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
RESULTS_DIR = BASE_DIR / "data" / "results"

# File paths
ozone_file = RAW_DATA_DIR / "CAzip_wf_ozone_2006to2020_Aug2025.csv"
pm10_file = RAW_DATA_DIR / "CAzip_wf_pm10_2006to2020_Aug2025.csv"
output_file = RESULTS_DIR / "LaJolla_air_quality_2010_2013_2016_2019.csv"

# Target ZIP code
target_zip = "92121"

# Target years
target_years = [2010, 2013, 2016, 2019]


def normalize_zip(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
        .str.zfill(5)
    )


def load_and_filter(file_path: Path, value_column: str, wildfire_column: str, output_column: str) -> pd.DataFrame:
    df = pd.read_csv(file_path, low_memory=False)

    print(f"   Original data shape: {df.shape}")
    print(f"   Columns: {list(df.columns)}")

    missing_columns = {"zip", "date", value_column, wildfire_column} - set(df.columns)
    if missing_columns:
        raise KeyError(f"Missing required columns in {file_path.name}: {sorted(missing_columns)}")

    df = df.dropna(subset=["zip", "date"]).copy()
    df["zip"] = normalize_zip(df["zip"])

    filtered = df[df["zip"] == target_zip].copy()
    print(f"   Rows for ZIP {target_zip}: {len(filtered)}")

    filtered["date"] = pd.to_datetime(filtered["date"], errors="coerce")
    filtered = filtered.dropna(subset=["date"]).copy()
    filtered["year"] = filtered["date"].dt.year

    filtered = filtered[filtered["year"].isin(target_years)].copy()
    print(f"   Rows after year filter: {len(filtered)}")

    filtered = filtered[["date", value_column, wildfire_column]].copy()
    filtered.rename(
        columns={value_column: output_column, wildfire_column: f"{output_column}_wildfire"},
        inplace=True,
    )

    filtered = filtered.sort_values("date").drop_duplicates(subset=["date"], keep="first")
    print(f"   Filtered data ready: {len(filtered)} rows")

    return filtered


def main() -> None:
    print("=" * 60)
    print("Extracting Air Quality Data for ZIP Code:", target_zip)
    print("Target years:", target_years)
    print("=" * 60)

    print("\n1. Reading ozone data...")
    ozone_filtered = load_and_filter(
        ozone_file,
        value_column="max.o3",
        wildfire_column="wf_ozone",
        output_column="ozone",
    )

    print("\n2. Reading PM10 data...")
    pm10_filtered = load_and_filter(
        pm10_file,
        value_column="pm10",
        wildfire_column="wf_pm10",
        output_column="pm10",
    )

    print("\n3. Merging ozone and PM10 data...")
    merged_df = pd.merge(ozone_filtered, pm10_filtered, on="date", how="inner")

    print(f"   Merged data shape: {merged_df.shape}")
    print(f"   Date range: {merged_df['date'].min()} to {merged_df['date'].max()}")

    print("\n4. Checking data completeness...")
    missing_counts = merged_df.isnull().sum()
    print(f"   Missing values:\n{missing_counts}")

    years_present = sorted(merged_df["date"].dt.year.unique())
    print(f"   Years present: {years_present}")

    print("\n   Rows per year:")
    for year in target_years:
        count = len(merged_df[merged_df["date"].dt.year == year])
        expected = 366 if year == 2016 else 365
        pct = (count / expected) * 100
        print(f"   {year}: {count} / {expected} days ({pct:.1f}%)")

    print("\n5. Saving to CSV...")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    merged_df = merged_df.sort_values("date")
    merged_df.to_csv(output_file, index=False)

    print(f"   Saved to: {output_file}")
    print(f"   Total rows: {len(merged_df)}")
    print(f"   Columns: {list(merged_df.columns)}")

    print("\n6. Data preview:")
    print("=" * 60)
    print(merged_df.head(10))
    print("...")
    print(merged_df.tail(10))
    print("=" * 60)

    print("\n7. Quick statistics:")
    print("=" * 60)

    for year in target_years:
        year_data = merged_df[merged_df["date"].dt.year == year]
        print(f"\n{year}:")
        print(f"  Ozone - mean: {year_data['ozone'].mean():.3f}, max: {year_data['ozone'].max():.3f}")
        print(
            "  Ozone wildfire - mean: "
            f"{year_data['ozone_wildfire'].mean():.3f}, max: {year_data['ozone_wildfire'].max():.3f}"
        )
        print(f"  PM10 - mean: {year_data['pm10'].mean():.1f}, max: {year_data['pm10'].max():.1f}")
        print(
            "  PM10 wildfire - mean: "
            f"{year_data['pm10_wildfire'].mean():.1f}, max: {year_data['pm10_wildfire'].max():.1f}"
        )

    print("\n" + "=" * 60)
    print("Done!")


if __name__ == "__main__":
    main()

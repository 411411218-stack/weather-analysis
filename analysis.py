import argparse
import csv
import importlib
import importlib.util
from pathlib import Path
from statistics import mean


def _to_float(value: str):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def run_analysis_without_pandas(csv_path: Path) -> None:
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print("The dataset is empty. Nothing to analyze.")
        return

    columns = reader.fieldnames or []
    print(f"Loaded {len(rows)} rows and {len(columns)} columns from {csv_path} (stdlib mode).")
    print("\nColumns:")
    print(", ".join(columns))

    numeric_values = {
        col: [v for v in (_to_float(r.get(col)) for r in rows) if v is not None] for col in columns
    }
    numeric_values = {k: v for k, v in numeric_values.items() if v}

    if not numeric_values:
        print("\nNo numeric columns found for summary statistics.")
    else:
        print("\nSummary statistics for numeric columns:")
        for col, values in numeric_values.items():
            print(
                f"- {col}: count={len(values)}, mean={mean(values):.2f}, "
                f"min={min(values):.2f}, max={max(values):.2f}"
            )

    temp_col = next((c for c in ["temp_c", "temperature_c", "temperature"] if c in columns), None)
    date_col = next((c for c in ["date", "timestamp", "day"] if c in columns), None)
    if temp_col and numeric_values.get(temp_col):
        hottest = max(rows, key=lambda r: _to_float(r.get(temp_col)) or float("-inf"))
        hottest_date = hottest.get(date_col, "<unknown>") if date_col else "<index unavailable>"
        print(f"\nHottest observation: {hottest.get(temp_col)} from {hottest_date}")


def run_analysis_with_pandas(csv_path: Path) -> None:
    pd = importlib.import_module("pandas")
    df = pd.read_csv(csv_path)

    if df.empty:
        print("The dataset is empty. Nothing to analyze.")
        return

    print(f"Loaded {len(df)} rows and {len(df.columns)} columns from {csv_path} (pandas mode).")
    print("\nColumns:")
    print(", ".join(df.columns.astype(str)))

    numeric_df = df.select_dtypes(include="number")
    if numeric_df.empty:
        print("\nNo numeric columns found for summary statistics.")
    else:
        print("\nSummary statistics for numeric columns:")
        print(numeric_df.describe().round(2).to_string())

    temp_col = next((c for c in ["temp_c", "temperature_c", "temperature"] if c in df.columns), None)
    date_col = next((c for c in ["date", "timestamp", "day"] if c in df.columns), None)
    if temp_col:
        hottest_idx = df[temp_col].idxmax()
        hottest = df.loc[hottest_idx]
        hottest_date = hottest[date_col] if date_col else hottest_idx
        print(f"\nHottest observation: {hottest[temp_col]} from {hottest_date}")


def run_analysis(csv_path: Path) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"Input file not found: {csv_path}")

    if importlib.util.find_spec("pandas") is None:
        print("pandas is not installed. Running with Python stdlib fallback.")
        run_analysis_without_pandas(csv_path)
    else:
        run_analysis_with_pandas(csv_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze weather data from a CSV file.")
    parser.add_argument("csv", nargs="?", default="weather.csv", help="Path to weather CSV file")
    args = parser.parse_args()
    run_analysis(Path(args.csv))


if __name__ == "__main__":
    main()

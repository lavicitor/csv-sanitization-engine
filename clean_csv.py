#!/usr/bin/env python3
"""CSV Cleaner - removes duplicates, empty rows, and stray whitespace from a CSV file."""

import argparse
import sys
from pathlib import Path

import pandas as pd


def csv_path_type(value):
    """argparse type= converter: validate the path and return it as a Path object."""
    path = Path(value)

    if not path.exists():
        raise argparse.ArgumentTypeError(f"{value} does not exist")

    if not path.is_file():
        raise argparse.ArgumentTypeError(f"{value} is not a file")

    return path


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Clean a CSV file: remove duplicates, empty rows, and stray whitespace."
    )
    parser.add_argument("csv_path", type=csv_path_type, help="Path to the CSV file to clean")
    return parser.parse_args()


def load_csv(path):
    """Load a CSV file into a DataFrame, handling common encoding variations."""
    try:
        return pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        # Fallback for common Windows/Excel CSV exports
        return pd.read_csv(path, encoding="cp1252")


def clean_data(df):
    """Remove fully empty rows, strip whitespace, and drop duplicate rows. Returns (cleaned_df, stats)."""
    before = len(df)
    df = df.dropna(how="all").copy()
    empty_rows_removed = before - len(df)

    # Safely convert float representations of integers to nullable integers
    for col in df.select_dtypes(include="float").columns:
        valid_floats = df[col].dropna()
        if not valid_floats.empty and (valid_floats == valid_floats.astype("int64")).all():
            df[col] = df[col].astype("Int64")

    # Safely strip strings without crashing on non-string or NaN object types
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)

    before = len(df)
    df = df.drop_duplicates()
    duplicate_rows_removed = before - len(df)

    stats = {
        "empty_rows_removed": empty_rows_removed,
        "duplicate_rows_removed": duplicate_rows_removed,
        "final_count": len(df),
    }
    return df, stats


def save_cleaned_csv(df, original_path):
    """Write the cleaned DataFrame to <name>_clean.csv (no index column) and return the output path."""
    output_path = original_path.with_name(f"{original_path.stem}_clean{original_path.suffix}")
    df.to_csv(output_path, index=False)
    return output_path


def print_summary(stats, original_count, output_path):
    """Print a formatted summary of the cleaning results."""
    print("\nSummary:")
    print(f"  Original rows:          {original_count}")
    print(f"  Empty rows removed:     {stats['empty_rows_removed']}")
    print(f"  Duplicate rows removed: {stats['duplicate_rows_removed']}")
    print(f"  Final rows:             {stats['final_count']}")
    print(f"\nCleaned file written to: {output_path}")


def main():
    """Entry point: parse arguments, load, clean, save, and report on the CSV."""
    args = parse_args()
    print(f"Reading file: {args.csv_path}")

    try:
        df = load_csv(args.csv_path)
    except pd.errors.EmptyDataError:
        print(f"Error: {args.csv_path} is empty or contains no data", file=sys.stderr)
        sys.exit(1)
    except (pd.errors.ParserError, UnicodeDecodeError) as e:
        print(f"Error: {args.csv_path} could not be parsed as CSV ({e})", file=sys.stderr)
        sys.exit(1)

    original_count = len(df)
    print(f"Original row count: {original_count}")

    df, stats = clean_data(df)

    try:
        output_path = save_cleaned_csv(df, args.csv_path)
    except OSError as e:
        print(f"Error: could not write output file ({e})", file=sys.stderr)
        sys.exit(1)

    print_summary(stats, original_count, output_path)


if __name__ == "__main__":
    main()
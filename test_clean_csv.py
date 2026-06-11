"""Unit and integration tests for clean_csv.py using pytest."""

import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

# Import the functions from your script
from clean_csv import clean_data, load_csv, main, save_cleaned_csv


# =====================================================================
# 1. UNIT TESTS (Testing clean_data logic in isolation)
# =====================================================================

def test_clean_data_strips_whitespace():
    """Verify that leading and trailing whitespaces are stripped from string columns."""
    df = pd.DataFrame({
        "name": ["  Alice", "Bob  ", "  Charlie  "],
        "city": ["New York", "  London", "Tokyo"]
    })
    
    cleaned_df, _ = clean_data(df)
    
    assert cleaned_df["name"].tolist() == ["Alice", "Bob", "Charlie"]
    assert cleaned_df["city"].tolist() == ["New York", "London", "Tokyo"]


def test_clean_data_removes_duplicates_and_empty_rows():
    """Verify that identical rows and completely empty rows are removed, tracking stats correctly."""
    df = pd.DataFrame({
        "id": [1, 2, 2, None],
        "value": ["A", "B", "B", None]
    })
    
    cleaned_df, stats = clean_data(df)
    
    assert stats["empty_rows_removed"] == 1
    assert stats["duplicate_rows_removed"] == 1
    assert stats["final_count"] == 2
    assert len(cleaned_df) == 2


def test_clean_data_downcasts_floats_to_nullable_integers():
    """Verify that float columns representing whole numbers convert to Int64, preserving NaNs."""
    df = pd.DataFrame({
        "ints_as_floats": [1.0, 2.0, None, 4.0],
        "actual_floats": [1.5, 2.0, None, 4.5],
        "dummy": ["keep", "this", "row", "alive"]  # Prevents how="all" from dropping the row
    })
    
    cleaned_df, _ = clean_data(df)
    
    # ints_as_floats should safely convert to Pandas nullable integer 'Int64'
    assert cleaned_df["ints_as_floats"].dtype == "Int64"
    assert cleaned_df["ints_as_floats"].iloc[0] == 1
    assert pd.isna(cleaned_df["ints_as_floats"].iloc[2])


def test_clean_data_handles_mixed_object_types_safely():
    """Verify that object columns containing non-string entities or missing values don't crash .str.strip()."""
    df = pd.DataFrame({
        "mixed_col": ["  text  ", 123, None, "more text  "],
        "dummy": ["keep", "this", "row", "alive"]  # Prevents how="all" from dropping the row
    })
    
    cleaned_df, _ = clean_data(df)
    
    assert cleaned_df["mixed_col"].iloc[0] == "text"
    assert cleaned_df["mixed_col"].iloc[1] == 123
    assert pd.isna(cleaned_df["mixed_col"].iloc[2])
    assert cleaned_df["mixed_col"].iloc[3] == "more text"


# =====================================================================
# 2. INTEGRATION TESTS (Testing File I/O & Encodings)
# =====================================================================

def test_load_csv_handles_windows_encoding(tmp_path):
    """Verify the multi-encoding fallback works flawlessly for legacy CP1252/Latin-1 files."""
    csv_file = tmp_path / "legacy_data.csv"
    
    # Write sample data using Windows-1252 character map (e.g., smart quotes/accents)
    with open(csv_file, "w", encoding="cp1252") as f:
        f.write("id,employee\n1,François\n2,Renée\n")
        
    # Standard pd.read_csv() blows up with UnicodeDecodeError here. 
    # load_csv should automatically catch it and fall back smoothly.
    df = load_csv(csv_file)
    assert df.shape == (2, 2)
    assert df["employee"].iloc[0] == "François"


def test_save_cleaned_csv_naming_convention(tmp_path):
    """Verify that the output file appends '_clean' natively to its parent directory."""
    original_file = tmp_path / "raw_dataset.csv"
    df = pd.DataFrame({"col": [1, 2]})
    
    output_path = save_cleaned_csv(df, original_file)
    
    assert output_path.name == "raw_dataset_clean.csv"
    assert output_path.exists()


# =====================================================================
# 3. END-TO-END & CLI ERROR HANDLING TESTS
# =====================================================================

def test_main_successful_flow(tmp_path, capsys):
    """Verify a perfect execution end-to-end through the main entry point."""
    input_file = tmp_path / "dirty.csv"
    
    # Create a realistic dirty file
    with open(input_file, "w", encoding="utf-8") as f:
        f.write("col1,col2\n")
        f.write("  val1  ,1.0\n")
        f.write("  val1  ,1.0\n")  # Duplicate
        f.write(",\n")             # Empty row
    
    # Simulate typing: python clean_csv.py /path/to/dirty.csv
    test_args = ["clean_csv.py", str(input_file)]
    
    with patch.object(sys, 'argv', test_args):
        main()
        
    # Capture terminal output prints
    captured = capsys.readouterr()
    
    assert "Original row count: 3" in captured.out
    assert "Empty rows removed:     1" in captured.out
    assert "Duplicate rows removed: 1" in captured.out
    assert "Final rows:             1" in captured.out
    
    # Confirm output file creation and content
    clean_file = tmp_path / "dirty_clean.csv"
    assert clean_file.exists()
    
    result_df = pd.read_csv(clean_file)
    assert result_df.iloc[0]["col1"] == "val1"
    assert result_df.iloc[0]["col2"] == 1


def test_main_exits_on_empty_file(tmp_path, capsys):
    """Verify the CLI tool catches an empty CSV and exits with exit code 1."""
    empty_file = tmp_path / "completely_blank.csv"
    empty_file.touch()  # Creates a 0-byte file
    
    test_args = ["clean_csv.py", str(empty_file)]
    
    with patch.object(sys, 'argv', test_args):
        # sys.exit(1) raises a SystemExit exception, which we expect to catch
        with pytest.raises(SystemExit) as sample_exception:
            main()
            
    captured = capsys.readouterr()
    assert sample_exception.value.code == 1
    assert "Error:" in captured.err
    assert "is empty or contains no data" in captured.err


def test_main_exits_on_non_existent_file(capsys):
    """Verify argparse rejects a file path that doesn't exist on disk."""
    test_args = ["clean_csv.py", "this_file_does_not_exist.csv"]
    
    with patch.object(sys, 'argv', test_args):
        with pytest.raises(SystemExit) as sample_exception:
            main()
            
    captured = capsys.readouterr()
    # Argparse errors out with code 2 on argument type validations
    assert sample_exception.value.code == 2
    assert "does not exist" in captured.err
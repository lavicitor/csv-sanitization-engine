# CSV Sanitization Engine 🚀

A production-grade, CLI data-cleaning pipeline built with Python and Pandas to automate standard corporate ETL processes.

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com/your-username/csv-sanitization-engine)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Pandas Version](https://img.shields.io/badge/pandas-2.0%2B-orange)](https://pandas.pydata.org/)
[![Test Suite](https://img.shields.io/badge/tests-pytest-blueviolet)](https://docs.pytest.org/)

## 📌 Overview

In enterprise data engineering, messy source data compromises downstream analytics, machine learning pipelines, and database integrity. The **CSV Sanitization Engine** is a lightweight, high-performance command-line interface (CLI) tool engineered to automate structural data purification.

Unlike native scripts that crash on mixed data types or foreign file formats, this engine implements defensive programming patterns to ensure deterministic execution on highly volatile corporate datasets.

## 🚀 Key Features

* **Structural Purging:** Automatically drops fully empty rows and structural duplicate records, tracking and outputting detailed processing metrics to `stdout`.
* **Stray Whitespace Sanitization:** Dynamically isolates text-based columns (`object` dtypes) and strips out implicit padding without corrupting mixed structures or throwing `AttributeErrors` on missing/numerical data.
* **Intelligent Type Downcasting:** Scans floating-point coordinates and contextually converts integer-like sequences to the modern Pandas `Int64` nullable integer type. This preserves blank records natively without forcing numeric columns into ugly float representations.
* **Multi-Encoding Resilience:** Built-in catch-and-fallback mechanism to transparently decode standard `UTF-8` streams as well as legacy Windows/Excel exports (`CP1252` / `Latin-1`), eliminating silent `UnicodeDecodeError` runtime crashes.
* **Pipeline Automation Ready:** Leverages standard POSIX exit status codes (`0` for success, `1` for data errors, `2` for argument validation errors) and isolates exceptions to `sys.stderr`, making it immediately ready for bash automation or cron scheduling.

---

## 📊 Pipeline Transformation Example

### Before Ingestion (Messy Input)
| id | employee | score |
| :--- | :--- | :--- |
| `1.0` | `  François` | `92.5` |
| `2.0` | `Renée  ` | `88.0` |
| `2.0` | `Renée  ` | `88.0` *(Duplicate)* |
| `NaN` | `NaN` | `NaN` *(Empty Row)* |
| `4.0` | `Alex` | `NaN` |

### After Engine Execution (Sanitized Output)
| id | employee | score |
| :--- | :--- | :--- |
| `1` | `François` | `92.5` |
| `2` | `Renée` | `88.0` |
| `<NA>` | `NaN` | `NaN` |
| `4` | `Alex` | `NaN` |

> 💡 **Notice:** Duplicate and structural whitespace instances are purged cleanly. The `id` column has been automatically downcast to a clean nullable integer (`Int64`), maintaining database compatibility while keeping missing records un-mutated.

---

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/your-username/csv-sanitization-engine.git](https://github.com/your-username/csv-sanitization-engine.git)
cd csv-sanitization-engine
```

### 2. Isolate the Environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Core Dependencies
```bash
pip install pandas pytest
```

## 💻 Usage Guide

Pass the target CSV file directly into the script as a positional terminal parameter:
```Bash
python clean_csv.py path/to/your/dataset.csv
```

Sample Standard Terminal Trace
```
Reading file: path/to/your/dataset.csv
Original row count: 5

Summary:
  Original rows:          5
  Empty rows removed:     1
  Duplicate rows removed: 1
  Final rows:             3

Cleaned file written to: path/to/your/dataset_clean.csv
```

## 🧪 Automated Regression Tests

The engine features a fully automated test architecture utilizing pytest. Tests aggressively cover individual column processing logic, file encodings, data frames containing missing properties, empty source matrices, and strict CLI execution path validation.

To fire up the test suite:
```bash
pytest -v
```

### Test Suite Output Verification

```
test_clean_csv.py::test_clean_data_strips_whitespace PASSED
test_clean_csv.py::test_clean_data_removes_duplicates_and_empty_rows PASSED
test_clean_csv.py::test_clean_data_downcasts_floats_to_nullable_integers PASSED
test_clean_csv.py::test_clean_data_handles_mixed_object_types_safely PASSED
test_clean_csv.py::test_load_csv_handles_windows_encoding PASSED
test_clean_csv.py::test_save_cleaned_csv_naming_convention PASSED
test_clean_csv.py::test_main_successful_flow PASSED
test_clean_csv.py::test_main_exits_on_empty_file PASSED
test_clean_csv.py::test_main_exits_on_non_existent_file PASSED

=========================== 9 passed in 0.22s ===========================
```

## ⚙️ Architecture Design

The core platform features decoupled procedural functions built to facilitate scalability and easy integration into massive cloud infrastructure layers (such as AWS Lambda layers or Airflow tasks):

- csv_path_type(value): Custom validation hook interfacing with argparse to isolate bad file configurations before loading objects into local memory.
- load_csv(path): Encapsulated extraction layer handling dynamic multi-encoding decoders.
- clean_data(df): A completely pure transformation matrix containing zero hard-coded dependencies.
- save_cleaned_csv(df, original_path): The deterministic load layer generating consistent file structures automatically.
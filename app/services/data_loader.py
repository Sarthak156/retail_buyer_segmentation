import io
import csv
import pandas as pd
import numpy as np

class DataValidationError(ValueError):
    pass


def read_csv_bytes(raw, max_rows=100_000, max_columns=200):
    if not raw:
        raise DataValidationError('The uploaded file is empty.')
    try:
        text = raw.decode('utf-8-sig')
        reader = csv.reader(io.StringIO(text), strict=True)
        expected_width = None
        for row_number, record in enumerate(reader, start=1):
            if not record:
                continue
            if expected_width is None:
                expected_width = len(record)
            elif len(record) != expected_width:
                raise DataValidationError(f'Malformed CSV: row {row_number} has {len(record)} fields; expected {expected_width}.')
    except DataValidationError:
        raise
    except Exception as exc:
        raise DataValidationError(f'Could not read this CSV. Check its delimiter, quoting, and UTF-8 encoding. ({type(exc).__name__})') from None
    try:
        frame = pd.read_csv(io.BytesIO(raw), low_memory=False)
    except Exception as exc:
        raise DataValidationError(f'Could not read this CSV. Check its delimiter, quoting, and encoding. ({type(exc).__name__})') from None
    if frame.empty:
        raise DataValidationError('The CSV has headers but no data rows.')
    if frame.shape[0] > max_rows or frame.shape[1] > max_columns:
        raise DataValidationError(f'Dataset is too large to process (limit: {max_rows:,} rows and {max_columns} columns).')
    frame.columns = [str(c).strip() for c in frame.columns]
    if not len(frame.columns) or any(not c for c in frame.columns):
        raise DataValidationError('Every column must have a non-empty header.')
    if frame.columns.duplicated().any():
        raise DataValidationError('Column names must be unique.')
    if frame.dropna(how='all').shape[1] == 0:
        raise DataValidationError('No usable columns were found.')
    return frame


def quality_report(df):
    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    # Numeric-looking text columns are suggested as numeric, but source data stays untouched.
    for col in df.select_dtypes(exclude=[np.number]).columns:
        converted = pd.to_numeric(df[col], errors='coerce')
        if converted.notna().sum() >= max(2, int(df[col].notna().sum() * .8)) and converted.notna().sum() > 0:
            numeric.append(col)
    missing = df.isna().sum().to_dict()
    constant = [c for c in df.columns if df[c].nunique(dropna=True) <= 1]
    return {
        'rows': int(len(df)), 'columns': int(len(df.columns)),
        'missing_total': int(df.isna().sum().sum()),
        'missing_by_column': {str(k): int(v) for k,v in missing.items() if v},
        'duplicates': int(df.duplicated().sum()), 'constant_columns': constant,
        'numeric_candidates': numeric,
        'dtypes': {str(c): str(df[c].dtype) for c in df.columns},
    }

# Testing guide and execution record

## Run

```powershell
python -m pytest -q
```

Tests use temporary Flask workspace directories and generated in-memory CSVs. They do not rely on the bundled demonstration data.

## Coverage

| Test area | What is checked |
|---|---|
| CSV ingestion | usable CSV parse, empty input rejection, basic schema/data quality |
| Quality | missing cells, duplicates, constant fields, numeric-looking text, categorical fields |
| Clustering | reproducible-valid K-Means output, cluster labels, summary total |
| Validation | invalid K, insufficient rows, excessive selected-feature missingness |
| Routes | home/about/health, upload page workflow, CSRF and extension rejection |
| Exports | customer labels, cluster summary and quality CSV endpoints |
| Isolation | a separate browser session cannot view prior session results |
| Deployment config | Vercel temporary storage, upload limit, secure-cookie settings and oversized-upload message |

## Test cases

| ID | Input | Expected outcome |
|---|---|---|
| T01 | CSV with headers and rows | DataFrame loaded and schema reported |
| T02 | empty bytes | `DataValidationError` |
| T03 | numeric, categorical, constant, missing and duplicate data | quality values match source |
| T04 | three clusters on separable numeric records | every eligible row has an integer label and summary counts total rows |
| T05 | K below 2 or K >= eligible rows | clear `AnalysisError` |
| T06 | selected feature mostly invalid | clear `AnalysisError` |
| T07 | valid multipart upload with CSRF | preview route rendered |
| T08 | unsupported extension / invalid CSRF | upload rejected with message |
| T09 | successful route analysis | dashboard and three CSV export routes return successfully |
| T10 | second client session | no access to first session result |

## Execution status

Executed in the prepared workspace on **2026-12-08** using `python -m pytest -q`: **11 passed**. The suite uses the project virtual environment and dependencies from `requirements.txt`. It covers a strict malformed-row parser, Vercel temporary storage settings, upload-limit messaging, CSRF rejection, route workflow, exports and separate-session isolation. The tests use generated synthetic records and do not establish clustering validity on real retail data. Re-run on the target Windows/Python environment before submission.

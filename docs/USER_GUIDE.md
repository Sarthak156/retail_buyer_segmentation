# User guide

## Launch

Use Python 3.10 or newer. In Windows PowerShell from the project directory:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:SECRET_KEY = [guid]::NewGuid().ToString() + [guid]::NewGuid().ToString()
python run.py
```

Visit http://127.0.0.1:5000. Keep the terminal open; Ctrl+C stops the server.

## Upload and inspect

Choose **Upload Dataset**, drop a `.csv` file or browse. The server rejects unsupported extensions, oversize files, empty/malformed input, excessive dimensions, and invalid headers with a clear message. Dataset preview includes rows, columns, data types, first ten records, missing cells, duplicate count, constant columns and missing-by-column values. A CSV with customer identifiers is allowed, but identifiers should usually not be selected as clustering features.

The included sample file is fabricated and intended only for a smoke test. Never treat it as a real customer study.

## Explore / configure

Open **Exploratory analysis** for descriptive statistics. Then open **Configure segmentation**. Choose at least two numeric columns with enough valid distinct values. Select K between 2 and 10; K must be lower than eligible row count and available distinct profiles. The application proposes likely columns only as a convenience; all analysis choices remain user controlled.

The processing workflow converts selected values to numbers, treats infinities as missing, rejects selected fields with excessive invalid values, median-imputes remaining missing cells, and standardizes features. Duplicates are retained and counted. Rows with every chosen feature missing are not assigned a cluster.

## Results

The dashboard displays the number of records and features, cluster count, silhouette if computed, cluster sizes, elbow/inertia diagnostics, a PCA visualization, computed profile values and evidence statements. Cluster labels are arbitrary integer IDs and can change when features or K change. They are not fixed persona names. Use the comparative values and context rather than assuming a label is “good” or “bad.”

The record table can be filtered by cluster. The screen shows at most 500 rows for usability; customer-label export includes all records. Exports include original records plus `Cluster`, cluster sizes/percentages, and per-column quality metadata. A subsequent upload clears prior results in the current session.

## Privacy and cleanup

Data is held in a session-specific subdirectory of `instance/workspaces` and is not exposed through a public download URL without a matching session. The app is intended for local learning and does not include authentication, automated expiry or production hosting controls. Avoid sensitive or identifiable customer data. Stop the application and remove `instance/workspaces/` when finished.

## Vercel deployment

Add `SECRET_KEY` to the Vercel project environment variables, then deploy from the repository root. The app exposes `/healthz` for a basic deployment check. Vercel uploads are limited to 4 MB and workspace files are stored in ephemeral `/tmp` storage, so results are not durable across cold starts or isolated instances. Use shared object/database storage before storing real or sensitive customer datasets online.

## Render deployment

The repository's `render.yaml` defines a Web Service using Gunicorn and `/healthz` for health checks. For an existing Render service, set the build command to `pip install -r requirements.txt` and the start command to `gunicorn run:app --bind 0.0.0.0:$PORT`. A root `app.py` compatibility entrypoint is also provided for existing services configured to run `python app.py`. Set a strong `SECRET_KEY` in Render's environment settings. Render's local filesystem is temporary unless a persistent disk is configured.

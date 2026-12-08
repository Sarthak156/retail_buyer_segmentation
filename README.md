# Retail Buyer Segmentation & Customer Intelligence Dashboard

A Flask-based educational analytics application that accepts a user's own CSV, reports its quality, performs upload-driven K-Means segmentation on selected numeric features, and exports record labels and cluster summaries. It is inspired by the topics in [abdo-ghg/Retail-Buyer-Segmentation](https://github.com/abdo-ghg/Retail-Buyer-Segmentation) but is an independent implementation. The supplied demonstration CSV is synthetic—not real retail/customer data.

## Problem and objectives

Retail teams may have many customer records but no simple way to explore behavioral similarity. This project demonstrates a transparent unsupervised-learning workflow: inspect data, select features, scale them, evaluate and run K-Means, profile groups, and export results. It is an educational tool, not a production CRM recommendation engine.

## Features

- Upload-driven CSV processing; no bundled customer dataset is used as the main workflow.
- Safe extension/size checks, dimensions limits, header validation, preview and quality report.
- Detect missing cells, duplicate rows, constant columns, dtypes, and numeric candidates (including numeric-looking text).
- Select features and K (2–10); median imputation, infinity cleanup, StandardScaler, seeded K-Means.
- Current silhouette where computationally practical, elbow/inertia diagnostics, evidence-led cluster descriptions, cluster sizes, PCA projection.
- Session-scoped temporary workspaces, CSRF token on state-changing forms, no public URL for private uploads.
- CSV exports for all labeled records, cluster summary, and data quality information.
- Responsive interface, sample schema, tests, and undergraduate report documentation.

## Technology and architecture

Python 3.10+ · Flask · Pandas · NumPy · scikit-learn · Plotly.js charts · Jinja2 · pytest.

`retail_buyer_app/__init__.py` creates the Flask app. `routes/` handles page and form requests; `services/data_loader.py` validates and summarizes CSVs; `services/clustering.py` owns preprocessing, K-Means, diagnostics and profile evidence; `utils/session_store.py` scopes temporary files to a random browser-session workspace. Templates are in `retail_buyer_app/templates`; assets are under `public/static` so Vercel can serve them directly. Locally, user files are stored under `instance/workspaces/<random-id>/`; on Vercel, they use the ephemeral `/tmp` filesystem. There is no database.

### Folder structure

```text
retail_buyer_app/ Flask package, routes, processing services and templates
public/static/     CSS, JavaScript and downloadable synthetic sample CSV
instance/         local temporary session workspaces (ignored)
docs/             academic report, methods, algorithms, user guide, testing, viva
sample_data/      clearly identified synthetic example CSV
tests/            pytest checks
app.py            Render-compatible Flask entry point
run.py            local development entry point
api/index.py      Vercel Python entry point
requirements.txt  dependencies
```

## Windows / VS Code setup

Open this folder in VS Code. In PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:SECRET_KEY = [guid]::NewGuid().ToString() + [guid]::NewGuid().ToString()
python run.py
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Local URL: **http://127.0.0.1:5000**. Stop with Ctrl+C. `run.py` binds to loopback locally and uses `0.0.0.0` when a deployment `PORT` is set. Do not use Flask debug mode outside local development.

Run tests:

```powershell
python -m pytest -q
```

## Vercel deployment

1. Push the repository to GitHub, GitLab, or Bitbucket.
2. Import it in Vercel and keep the project root set to this repository.
3. Add `SECRET_KEY` in Vercel **Project Settings → Environment Variables** with a strong, stable random value.
4. Deploy. [`pyproject.toml`](pyproject.toml) explicitly sets Vercel's Flask entrypoint to [`api/index.py`](api/index.py). The Flask code lives in `retail_buyer_app/` so it cannot collide with Render's `app.py` entrypoint.
5. Verify `https://<your-project>.vercel.app/healthz` returns `{"status":"ok"}`.

Generate a secret locally, for example:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Vercel deployments use a 4 MB upload limit and ephemeral `/tmp` workspaces. Results may disappear after a serverless cold start or between isolated instances because this project has no database or object storage. Do not treat the hosted version as durable storage or upload sensitive customer data. For persistent/multi-instance use, replace the workspace implementation with a shared object store and session/result persistence.

## Render deployment

The repository includes [`render.yaml`](render.yaml) for a Render Blueprint deployment. It installs dependencies, generates a `SECRET_KEY`, runs Gunicorn against `run:app` on Render's `$PORT`, and checks `/healthz`. If an existing Render service has no `SECRET_KEY`, the app starts with a temporary process key and logs a warning; add a stable secret in the service environment to preserve sessions across restarts.

For an existing Render Web Service, set **Build Command** to `pip install -r requirements.txt` and **Start Command** to:

```text
gunicorn run:app --bind 0.0.0.0:$PORT
```

The repository also includes a root [`app.py`](app.py) compatibility entrypoint for services that already use `python app.py`. Prefer the Gunicorn command above for production. Render's filesystem is ephemeral unless a persistent disk is configured, so uploaded workspaces should be treated as temporary.

## CSV input

- UTF-8 or compatible CSV, header row, unique non-empty column names.
- Maximum 16 MB, 100,000 rows and 200 columns.
- At least two numeric or numeric-looking columns with varying values are needed to segment.
- One row per customer is a useful interpretation, but the app does not require a specific schema or fields such as `Annual Income`/`Spending Score`.
- Example: `customer_id,visits_per_month,avg_order_value` followed by one customer per row. The identifier should generally not be selected as a feature.
- Blank/invalid values in selected features are median-imputed if at most half of that selected feature is missing/invalid. Records with no usable values across the selected features are not clustered and have a blank Cluster label. Duplicate rows are detected and retained; remove them in source data if appropriate.

The sample can be downloaded in the app or found at `sample_data/sample_customers.csv`; it contains fabricated values for testing/demo only.

## How the analysis works

The backend replaces infinities with missing values, parses chosen fields as numeric, rejects features with excessive invalid/missing data, imputes remaining missing values by feature median, and scales features with `StandardScaler`. K-Means runs with `random_state=42`, `n_init=10`. The app calculates inertia for feasible K values and silhouette when the dataset is within the configured practical limit. It does not assert an objectively correct K. Cluster profile evidence compares feature means against overall medians and standard deviations; recommendations should be reviewed by a domain expert.

## Using the dashboard and exports

1. Open **Upload**, choose/drop a CSV, and inspect the first 10 records and quality findings.
2. Optionally visit **Exploratory analysis** for Pandas descriptive statistics.
3. Configure at least two useful numeric features and choose K from 2 through 10.
4. Inspect distribution, elbow/silhouette diagnostics, PCA projection, cluster profile evidence, and record assignments. Filter the table by cluster.
5. Download labeled-customer CSV, cluster-summary CSV, and quality-report CSV. These are tied to the latest successful run in that session. A fresh upload clears prior results.

Interactive charts use Plotly.js from a CDN; chart rendering requires internet access in the browser. Core analysis and CSV exports work on the server regardless.

## Security, privacy, and limitations

Uploads are never executed, filenames are not used as storage paths, file extension/size and data dimensions are checked, forms use CSRF tokens, and session IDs separate storage. Do not upload sensitive identifiers or regulated data. The educational app does not include authentication, multi-user hosting hardening, persistent audit logs, or automated expiry cleanup; remove `instance/workspaces/` after use. Deploy behind HTTPS with secure secret/configuration before any network exposure. Browser session cookie defaults are HTTP-only and SameSite=Lax.

K-Means is sensitive to outliers, feature choices, scaling and K, and assumes roughly compact groups in Euclidean feature space. The silhouette is not a business metric. PCA is a lossy 2D projection for visual inspection. Performance is bounded by the upload/row/column limits; expensive silhouette calculations are skipped over 10,000 eligible rows. The PDF report and categorical encoding are intentionally omitted; categorical columns are described but not used by K-Means.

## Tests and documentation

See `docs/TESTING.md` for test scope and results. Read `docs/USER_GUIDE.md` for detailed usage, `docs/METHODOLOGY.md` and `docs/ALGORITHMS.md` for ML details, and `docs/PROJECT_REPORT.md` for the academic draft. Results placeholders in the report must be populated after the student's own verified run.

## Troubleshooting

- **Import error:** activate `.venv` and reinstall requirements.
- **CSV rejected:** confirm extension, header row, unique headers, file size, delimiter, and encoding.
- **No numeric candidates:** ensure numeric values are represented consistently; columns containing mostly labels cannot be clustered directly.
- **Feature rejected:** selected column may have >50% invalid/missing values or be constant; correct the source or deselect it.
- **Few distinct records:** decrease K or choose better features; K must be less than eligible record count and distinct profiles.
- **Charts blank:** permit Plotly CDN access or inspect exported CSV; the chart library is external.
- **Session results gone:** browser session/workspace data is temporary; new upload clears results. Do not delete workspace files while the app is using them.

## Attribution

Subject-area inspiration: [Retail-Buyer-Segmentation repository](https://github.com/abdo-ghg/Retail-Buyer-Segmentation), consulted for broad ideas around EDA, customer grouping, K-Means and profiling. No source code or data from that repository is copied into this project. Third-party libraries are listed in `requirements.txt`; Plotly.js is loaded from its public CDN. No external stock assets are used.

## Future work

Add explicit duplicate-removal choices, downloadable HTML report, more robust upload encodings, categorical preprocessing options, workspace expiry cleanup, privacy-preserving account-level authentication, configurable resource controls, and comparison with alternative clustering algorithms. Such additions should be validated before making claims about outcomes.

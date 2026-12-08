# Retail Buyer Segmentation & Customer Intelligence Dashboard

## Preliminary pages

### Title page

**Project title:** Retail Buyer Segmentation & Customer Intelligence Dashboard  
**College:** [COLLEGE NAME]  
**Department:** [DEPARTMENT]  
**Student:** [STUDENT NAME]  
**Enrollment number:** [ENROLLMENT NUMBER]  
**Faculty guide:** [FACULTY GUIDE]  
**Academic year:** [ACADEMIC YEAR]  
**Submission date:** [DATE]

### Certificate placeholder

This is to certify that the project titled **Retail Buyer Segmentation & Customer Intelligence Dashboard** has been completed by [STUDENT NAME], enrollment [NUMBER], under my guidance for partial fulfillment of [PROGRAM/DEGREE].  
Guide signature: __________  Head of Department: __________  Date: __________

### Declaration placeholder

I, [STUDENT NAME], declare that this project report is my work completed under the guidance of [FACULTY GUIDE]. Sources and third-party software used are acknowledged.  
Signature: __________ Date: __________

### Acknowledgement placeholder

[Write a concise acknowledgement recognizing the faculty guide, department, institution, and any support actually received.]

### Abstract

This project presents a local Flask web application for exploring customer records and performing unsupervised K-Means segmentation on a user-uploaded CSV. The system validates the file, reports basic data-quality indicators, previews records, and allows a user to choose numeric features and a cluster count. Selected numeric values are checked for excessive missingness and unusable variation, median-imputed where appropriate, and standardized before K-Means. The application presents cluster sizes, descriptive feature profiles, inertia diagnostics, a silhouette value when practical, and a two-component PCA projection. It exports record-level cluster labels and summary and quality CSV files. It does not require a preloaded customer dataset, assume fixed business column names, or claim that resulting clusters are objectively correct. The implementation is intended for undergraduate learning and local use; its outputs require interpretation in business context.

### Table of contents placeholder

Generate/update this table in Word after formatting: Preliminary pages; Chapters 1–8; References; Appendices.

### List of figures and tables placeholder

Insert screenshots and rendered diagrams after running the application. Suggested figures: architecture, upload preview, configuration form, results dashboard, export example. Suggested tables: requirements, test cases, cluster profile from a verified run.

---

# Chapter 1: Introduction

## 1.1 Background

Retail datasets can contain records with differing levels of activity, purchase values, or product engagement. A single average may conceal meaningful variation. Segmentation groups records with similar measured characteristics so that analysts can summarize patterns and develop testable business hypotheses. Clustering is useful when predefined labels are unavailable, but the resulting groups depend on the data representation and algorithm choices.

## 1.2 Problem statement

A student or analyst may have a CSV of customer-level observations but lack a simple local tool to inspect its quality, select appropriate features, run a reproducible clustering analysis, interpret outputs, and export assignments. Many demonstrations are tightly coupled to a specific preloaded dataset and named columns, limiting reuse. This project addresses the educational workflow using user-supplied data without requiring fixed customer feature names.

## 1.3 Motivation

The project brings together data ingestion, quality checks, EDA, preprocessing, unsupervised learning, visualization, web application development, and technical reporting. It emphasizes transparent user choices and limitations rather than presenting clustering as an automatic source of correct business personas.

## 1.4 Objectives

1. Accept and validate a user's CSV through a Flask interface.
2. Display data preview, types, missingness, duplicates, and constant fields.
3. Let the user choose numeric features and K.
4. Implement a seeded K-Means workflow with scaling and suitable missing-value handling.
5. Provide cluster counts, profiles, diagnostics, PCA display, and downloadable CSV outputs.
6. Document architecture, methodology, tests, privacy scope, and limitations.

## 1.5 Scope

The application is intended for local educational use or bounded serverless demonstration deployments (16 MB locally and 4 MB on Vercel, 100,000 rows and 200 columns). It handles numeric K-Means features, simple median imputation, descriptive statistics and CSV exports. It does not include customer authentication, a database, durable serverless workspace storage, a PDF report, advanced categorical encodings, or causal/marketing uplift analysis.

## 1.6 Expected outcomes

A runnable Flask project, understandable upload-to-export workflow, reproducible code path for valid datasets, automated tests, sample synthetic CSV, and report draft. Actual analytical outcomes are data-dependent and must be recorded only after running the user's selected dataset.

# Chapter 2: Literature Review

## 2.1 Customer segmentation

Segmentation describes partitioning a population into subsets that share selected attributes. Traditional schemes may rely on demographic buckets, expert judgment, purchase rules, or manually maintained categories. Data-driven approaches can use statistical or machine-learning methods to discover patterns in observed variables. The interpretation is only as meaningful as the features, data quality and validation process.

## 2.2 Existing approaches

Common methods include rule-based grouping, RFM summaries (recency, frequency, monetary value), hierarchical clustering, K-Means, density-based clustering such as DBSCAN, and probabilistic mixture models. Rule-based approaches are accessible and transparent but depend on chosen thresholds. Hierarchical methods show nested relationships but can be expensive. Density-based methods can find non-spherical structures and noise, but their parameters can be difficult to tune. K-Means is computationally approachable and easy to profile, but requires K and favors compact Euclidean clusters.

## 2.3 Manual versus data-driven segmentation

Manual segmentation benefits from domain knowledge and can make business rules explicit. It may be inconsistent or difficult to scale. Data-driven segmentation can provide repeatable numeric grouping, but does not replace domain judgment; it can reproduce data collection biases or produce mathematically separated but unhelpful groups. Combining transparent rules with exploratory clustering can be valuable.

## 2.4 K-Means and alternatives

K-Means minimizes within-cluster squared distances and is commonly used for numeric observations after appropriate scaling. Alternative methods have different assumptions: hierarchical clustering does not require an initial partition but needs linkage choices; DBSCAN uses density and can mark noise but depends on neighborhood settings; Gaussian mixture models estimate probabilistic membership under distributional assumptions. No algorithm is universally best.

## 2.5 Limitations and project positioning

This project emphasizes a simple and reproducible K-Means teaching pipeline, not comparative algorithm benchmarking. The user selects columns and K. Inertia, silhouette and PCA aid exploration but cannot establish business validity. The software is positioned as a reusable local dashboard instead of a specific pretrained or fixed-schema predictor.

## 2.6 References

The following references are established sources; bibliographic details should be checked against the institution's required style before final submission:

- MacQueen, J. (1967). “Some methods for classification and analysis of multivariate observations.” *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability*, 1, 281–297.
- Lloyd, S. (1982). “Least squares quantization in PCM.” *IEEE Transactions on Information Theory*, 28(2), 129–137. DOI: 10.1109/TIT.1982.1056489.
- Rousseeuw, P. J. (1987). “Silhouettes: A graphical aid to the interpretation and validation of cluster analysis.” *Journal of Computational and Applied Mathematics*, 20, 53–65. DOI: 10.1016/0377-0427(87)90125-7.
- Jolliffe, I. T. (2002). *Principal Component Analysis* (2nd ed.). Springer. DOI: 10.1007/b98835.
- scikit-learn developers. “Clustering” and API documentation for `KMeans`, `silhouette_score`, `StandardScaler`, and `PCA`. https://scikit-learn.org/stable/ (accessed [DATE OF ACCESS]).
- Flask documentation. https://flask.palletsprojects.com/ (accessed [DATE OF ACCESS]).

# Chapter 3: Requirements Analysis

## 3.1 Functional requirements

| ID | Requirement |
|---|---|
| FR1 | Provide home, upload, preview, EDA, configuration, results, export and methodology views. |
| FR2 | Accept CSV only, enforce size and dimensions, and provide understandable errors. |
| FR3 | Show schema, preview and quality indicators. |
| FR4 | Allow the user to select numeric features and K in the supported range. |
| FR5 | Run server-side imputation, scaling, K-Means and diagnostics on uploaded data. |
| FR6 | Display assigned labels, sizes, computed profiles and charts. |
| FR7 | Export current assignments, cluster summary and quality report. |
| FR8 | Keep state isolated between browser sessions and invalidate prior run on new upload. |

## 3.2 Non-functional requirements

Usability: clear instructions, responsive layout and concise errors. Reproducibility: fixed random seed. Privacy: temporary session workspace and no public upload URL. Maintainability: separated Flask routes and services. Performance: file/dimension limits and silhouette limit. Security: CSRF checking, safe filename handling, upload type/size checks, HTTP-only/SameSite session cookie defaults.

## 3.3 Hardware requirements

A general-purpose Windows laptop/desktop with a modern multi-core CPU, 4 GB or more RAM recommended for typical educational datasets, and sufficient disk space for Python environment and temporary CSVs. These are practical recommendations, not benchmarked minimums.

## 3.4 Software requirements

Windows 10/11, Python 3.10+, VS Code (optional), pip, and dependencies listed in `requirements.txt`. A modern browser is required; Plotly CDN access is needed for interactive chart rendering.

## 3.5 Use cases

- **UC1 Upload data:** user chooses a CSV; system validates, stores in a session workspace and shows preview/quality.
- **UC2 Explore:** user reviews descriptive statistics and quality indicators.
- **UC3 Configure and analyze:** user selects features and K; system preprocesses and clusters.
- **UC4 Inspect:** user reviews diagnostics, profiles, PCA and cluster-filtered rows.
- **UC5 Export:** user downloads current labeled data and summaries.

## 3.6 Assumptions and constraints

Input is a tabular CSV with meaningful headers. At least two varying numeric features and more eligible rows than requested K are needed. Data quality and feature semantics are user's responsibility. The application has local single-user educational scope and no durable database.

# Chapter 4: System Design

## 4.1 Architecture

The browser sends form requests to Flask routes. Upload route validates bytes through the data loader, writes them in the session-specific workspace, and records compact state in JSON. Analysis route loads the current CSV, invokes the clustering service, and persists the current labeled CSV, summary CSV and chart/profile JSON. Export routes serve only the current session's generated files. Jinja templates render pages; Plotly JavaScript renders chart data sent by the server.

## 4.2 Modules

- `retail_buyer_app/__init__.py`: application factory, configuration, blueprints, request session setup and 413 handler.
- `retail_buyer_app/routes/main.py`: home and about/methodology pages.
- `retail_buyer_app/routes/upload.py`: upload, validation and preview.
- `retail_buyer_app/routes/analysis.py`: EDA, feature/K form and segmentation/dashboard.
- `retail_buyer_app/routes/exports.py`: session-bound CSV downloads.
- `retail_buyer_app/services/data_loader.py`: CSV parsing, data quality and candidate feature checks.
- `retail_buyer_app/services/clustering.py`: feature validation, imputation, scaling, K-Means, silhouette/inertia, PCA and profiles.
- `public/static/`: CSS, JavaScript and sample CSV assets, served by Vercel's static file layer and Flask on Render.
- `retail_buyer_app/utils/session_store.py`: workspace paths, JSON state and CSRF comparison.

## 4.3 Data flow diagram

```mermaid
flowchart LR
  U[User selects CSV] --> F[Flask upload route]
  F --> V[CSV validation and quality report]
  V --> W[Session-specific temporary workspace]
  W --> P[Preview and EDA]
  P --> C[User selects features and K]
  C --> D[Numeric parsing, validity checks, median imputation]
  D --> S[StandardScaler]
  S --> K[K-Means and diagnostics]
  K --> R[Cluster profiles, PCA and dashboard]
  R --> E[CSV exports]
```

## 4.4 Use-case diagram

```mermaid
flowchart TB
  User((Student / analyst))
  Upload[Upload and inspect CSV]
  Explore[Review quality and descriptive statistics]
  Configure[Choose features and K]
  Results[View clusters and profiles]
  Export[Download CSV outputs]
  User --> Upload
  User --> Explore
  User --> Configure
  User --> Results
  User --> Export
```

## 4.5 Activity diagram

```mermaid
flowchart TD
  A([Start]) --> B[Select CSV]
  B --> C{Valid CSV?}
  C -- No --> D[Show error]
  D --> B
  C -- Yes --> E[Preview and quality report]
  E --> F[Choose numeric features and K]
  F --> G{Enough valid distinct data?}
  G -- No --> H[Explain issue and revise selection]
  H --> F
  G -- Yes --> I[Impute and scale]
  I --> J[Fit K-Means]
  J --> K[Review and export]
  K --> L([End])
```

## 4.6 Sequence diagram

```mermaid
sequenceDiagram
  actor User
  participant Browser
  participant Flask as Flask routes
  participant Service as Data/ML services
  participant Store as Session workspace
  User->>Browser: Select CSV and submit
  Browser->>Flask: Multipart POST + CSRF token
  Flask->>Service: Validate bytes and summarize
  Service-->>Flask: DataFrame and quality metadata
  Flask->>Store: Save original CSV and session state
  Flask-->>Browser: Preview page
  User->>Browser: Select features and K
  Browser->>Flask: POST configuration + CSRF
  Flask->>Store: Load current session CSV
  Flask->>Service: Preprocess and cluster
  Service-->>Flask: Labels, summaries, diagnostics
  Flask->>Store: Save results for current session
  Flask-->>Browser: Results dashboard
```

## 4.7 Component interactions

Blueprints separate request concerns while services remain testable independently. The session cookie contains only random identifiers and CSRF token, not dataset contents. Workspace data is local and session scoped. Result JSON contains presentation metadata; CSV exports are produced from the same successful analysis output.

# Chapter 5: Methodology

## 5.1 Ingestion and validation

Pandas parses uploaded bytes. The app rejects empty input, missing/duplicate headers, excessive file size, rows or columns, and malformed CSV. The original file is stored unchanged for the session. Quality report records dtype, missing, duplicates and constants.

## 5.2 Feature selection and preprocessing

Only user-selected numeric fields enter the model. Numeric-looking text can be offered as a candidate, then converted with coercion. Infinities become missing. Features with excessive invalid values or no varying values are rejected/removed. Median imputation fills remaining missing cells. Rows missing all selected fields are excluded from fitting but preserved in output. StandardScaler transforms each feature as `z = (x − μ) / σ`, where `x` is a value, `μ` is the feature mean and `σ` its standard deviation.

Duplicates remain in the dataset because removal could change customer counts; the system reports them explicitly.

## 5.3 Exploratory data analysis

The application reports descriptive statistics and quality counters. The EDA page provides sampled numeric distributions, a correlation heatmap, a scatter plot for the first two numeric candidates, and IQR-based outlier counts. The dashboard includes cluster distributions, per-cluster feature means, model diagnostics, and a PCA projection. Numeric visualizations are sampled or limited where appropriate; they describe the uploaded data and do not establish cause.

## 5.4 K-Means

For observations `x_i`, centroids `μ_j`, and requested number `K`, the objective is `J = Σ_i min_j ||x_i − μ_j||²`. The app sets `random_state=42` and `n_init=10`. Labels are integer IDs, not ordered ranks or fixed persona names.

## 5.5 Elbow and silhouette

Inertia `J` is examined across feasible K values. Diminishing reductions can suggest a bend, but no automatic “optimal” K is declared. Silhouette for a point is `(b-a)/max(a,b)`, where `a` is within-cluster mean distance and `b` nearest other-cluster mean distance. It is calculated only if valid and practical under the current row threshold.

## 5.6 PCA and profile interpretation

PCA projects scaled features onto two directions of high variance. Cluster sizes are counts and percentages. Feature means are compared against overall medians; differences of at least 0.35 overall standard deviations are described as above/below typical with numeric evidence. This is deliberately descriptive and should not be interpreted as a fixed customer persona or causal business claim.

## 5.7 Export

The labeled CSV preserves uploaded fields and appends `Cluster`; excluded records receive a blank label. The summary file contains cluster count and percentage. The quality report lists columns, dtypes, missing counts, constant flags and duplicate count.

# Chapter 6: Implementation

## 6.1 Software architecture and routes

The app factory registers routes and applies configuration. The principal routes are `/`, `/about`, `/upload`, `/preview`, `/analysis`, `/segment`, `/dashboard`, `/export/customers`, `/export/summary`, and `/export/quality.csv`. POST forms use a CSRF token. A 413 handler renders a friendly size-limit response.

## 6.2 Processing

CSV validation and quality reporting live in `data_loader.py`. `clustering.py` constructs the selected numeric frame, cleans infinities, validates missingness and variation, imputes median values, scales, fits K-Means, and calculates diagnostics and profiles. The analysis route serializes only JSON-compatible values for presentation and stores CSV artifacts.

## 6.3 Session handling and security

Each browser session receives a random workspace ID held in Flask's signed session. Locally and on Render, uploaded bytes are stored under that ID in the app workspace; on Vercel, the app uses an ephemeral `/tmp` directory. Mutable per-user datasets are not module globals. Original filenames are not storage paths. A new upload deletes prior result artifacts. Vercel requires an environment-provided `SECRET_KEY`; Render uses one when configured, otherwise it logs a warning and generates a process-local key, which invalidates sessions on restart. The application does not implement auto-expiry, authentication, malware scanning, shared serverless persistence, or production-grade deployment hardening.

## 6.4 Dashboard and exports

Jinja renders metrics and table values. Plotly.js draws distribution, diagnostic, and PCA charts from computed server-side results. The server caps on-screen records at 500 while CSV export includes the full current result. If Plotly's CDN is unavailable, charts may not render; analysis and CSV generation are server-side.

## 6.5 Error handling and implementation decisions

Input errors are returned through user-facing messages. Constant/mostly invalid selected features are not silently imputed into plausible-looking clusters. Duplicate data is reported, not removed. Categorical columns are not encoded in the current scope. The sample data is synthetic and is not a default analysis input.

# Chapter 7: Testing and Results

## 7.1 Test strategy

Pytest tests cover service validation, data quality, clustering invariants, route workflow, export response, CSRF rejection and session isolation using temporary directories and generated data. Run `python -m pytest -q` from the project root.

## 7.2 Test case table

| ID | Input | Expected output | Actual output | Status |
|---|---|---|---|---|
| T01 | Valid CSV | Parsed and previewed | Route upload and preview covered | Passed in suite |
| T02 | Empty CSV | Rejected by validator | `DataValidationError` asserted | Passed in suite |
| T03 | Missing/duplicate/constant data | Quality measures reported | Counters and candidate detection asserted | Passed in suite |
| T04 | Valid features and K | Labels and summary generated | Cluster labels and count totals asserted | Passed in suite |
| T05 | Invalid K / insufficient data | Clear validation error | `AnalysisError` asserted | Passed in suite |
| T06 | Invalid extension / CSRF | Request rejected | User-facing rejection asserted | Passed in suite |
| T07 | CSV exports | Current session CSVs returned | Customer, summary and quality endpoints checked | Passed in suite |
| T08 | Separate session | No cross-session result access | Second client redirected without access to result | Passed in suite |

The suite was executed in the prepared workspace on 2026-12-08 with `python -m pytest -q`: **14 passed**. Dependencies were installed from the project's requirements file. It includes CSV validation, health-route, Render and Vercel entrypoint/configuration, static asset, clustering, route, export, CSRF and session-isolation checks. Re-run on the target deployment before final submission.

## 7.3 Results and screenshots

No empirical result is embedded because cluster outputs depend on the actual dataset and selected features. Run a verified analysis and add: dataset provenance/description, selected features, K, actual cluster size table, actual silhouette or reason unavailable, screenshots, and interpretation supported by computed profiles. Do not use synthetic demo data as evidence of real customer behavior.

## 7.4 Discussion and limitations

Clustering labels are relative to selected features and K. K-Means is sensitive to outliers, scale, initialization and non-spherical structure. Silhouette and inertia do not establish business value. The EDA page includes numeric distributions, correlation, scatter and IQR outlier summaries; PDF reporting is not implemented. The app is not multi-user production software and does not expire workspaces automatically.

# Chapter 8: Conclusion and Future Scope

## 8.1 Summary

The project provides an upload-driven local workflow connecting CSV checks, feature selection, numeric preprocessing, K-Means, interpretation aids, a dashboard and CSV exports. Its architecture separates Flask routes from processing services and supports testing without a fixed bundled dataset.

## 8.2 Objectives achieved

The application implements CSV upload and validation, data preview and quality checks, user-selected numeric features and K, reproducible clustering, cluster metrics/profiles, PCA and diagnostics, session-bound exports, and technical documentation. Testing execution and actual dataset results must be filled from the student's run.

## 8.3 Practical usefulness

The app can help students understand the full path from raw tabular data to exploratory clusters and appreciate the role of preprocessing and interpretation. It does not automate business strategy or establish causal customer categories.

## 8.4 Future improvements

Potential work includes user-controlled duplicate handling, feature histograms/correlation/outlier views, support for well-documented categorical encoding, alternative clustering comparisons, richer report export, workspace expiry, authentication and hardened deployment, resource-aware background processing, and evaluation with domain experts and appropriate outcome measures.

# References and appendices

See Chapter 2 for sources. Use `docs/USER_GUIDE.md` for installation and instructions, `docs/METHODOLOGY.md` and `docs/ALGORITHMS.md` for method details, and `docs/VIVA_QUESTIONS.md` for viva preparation.

## Appendix A: Example schema

`customer_id, visits_per_month, avg_order_value, annual_spend, items_per_order` — sample values in the repository are synthetic. `customer_id` is an identifier, not generally a useful distance feature.

## Appendix B: Important formulas

- Standardization: `z = (x − μ)/σ`.
- K-Means objective: `J = Σ_i min_j ||x_i − μ_j||²`.
- Silhouette: `s = (b − a)/max(a,b)`.

## Appendix C: Report completion checklist

Fill institutional and student placeholders; insert rendered diagrams/screenshots; record actual software versions; execute tests and copy actual output; run a documented dataset; report real profiles and metrics only; format references to college style; update date/access date.

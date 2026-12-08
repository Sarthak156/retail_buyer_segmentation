# Methodology

## End-to-end flow

1. **Receive CSV:** Flask accepts one `.csv` file, enforces a 16 MB local request limit (4 MB on Vercel because of platform request limits), and reads the file as data only. Data dimensions are limited to 100,000 rows and 200 columns. The client filename is display metadata, never a filesystem path.
2. **Validate schema:** Pandas parses the file, strips surrounding whitespace from headers, rejects empty data, duplicate/blank headers, and reports rows, columns, dtypes, missing counts, duplicate records and constant columns. Numeric candidates include native numeric columns and text columns that parse successfully for at least 80% of nonblank values.
3. **Inspect:** The preview shows the first ten rows. EDA reports Pandas descriptive statistics and quality measures, sampled numeric distributions, pairwise correlations, a scatter plot for the first two numeric candidates, and IQR-based outlier counts. Original uploaded bytes remain unchanged in a workspace.
4. **Select features and K:** The user selects at least two numeric candidate columns and enters `K` from 2 to 10. Business meanings are not inferred from mandatory named fields.
5. **Prepare:** Selected features are coerced to numeric; positive and negative infinity are converted to missing. Features with fewer than half of rows valid, or with no variance, are unsuitable. Records missing every selected value are excluded from training and receive blank cluster labels. Remaining missing cells are median-imputed. StandardScaler centers and scales each feature.
6. **Fit:** K-Means uses a fixed seed (42) and `n_init=10`. Request validation checks data count and distinct profiles relative to K. A cluster integer is assigned to each eligible record.
7. **Evaluate:** Inertia is calculated across feasible K values up to 8; silhouette is calculated when the number of records is at most 10,000 and at least two labels exist. Silhouette is shown with its range/context; unavailable values are not fabricated.
8. **Profile:** The app computes cluster counts/percentages and means on imputed selected features. Evidence descriptions compare each cluster mean to overall feature medians, normalized by overall standard deviation; differences below 0.35 standard deviations are not emphasized. This is an interpretation aid, not a persona classifier.
9. **Visualize:** A PCA two-component projection is created from scaled training values when possible. It is a lossy display coordinate system. Cluster counts and diagnostics are shown with Plotly.
10. **Export:** Labeled original rows, cluster summary, and quality report are downloaded as CSV. The latest upload invalidates previous results in that session.

## Design choices and caveats

Duplicate rows are detected but retained so the system does not silently alter the source population. Numeric parsing and imputation are applied only to the selected feature matrix. Original fields are preserved in the record export. The scaled values are used for Euclidean K-Means so larger-unit columns do not dominate solely due to measurement scale. K-Means can still be affected by outliers, initialization, and arbitrary K. Recommendations must be considered as hypotheses and validated using business context.

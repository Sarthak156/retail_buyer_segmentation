# Viva questions and concise answers

1. **What is customer segmentation?** Grouping customers by shared characteristics or behavior for analysis; this project uses unsupervised numeric clustering.
2. **Why use segmentation?** It can help explore heterogeneous behavior and form hypotheses for differentiated service, subject to validation.
3. **What is Flask?** A lightweight Python web framework that maps HTTP requests to view functions and renders templates.
4. **What is a Flask route?** A URL and HTTP-method mapping to a Python function.
5. **What is Jinja2?** Flask's template engine for inserting server-side values into HTML.
6. **What does Pandas provide here?** CSV parsing, DataFrame operations, type summaries, missingness, descriptive statistics and CSV export.
7. **What is NumPy used for?** Numeric arrays and operations, including handling non-finite feature values.
8. **Is K-Means supervised?** No. It does not use a known target label; it groups by feature-space similarity.
9. **What is a centroid?** The mean feature vector of points assigned to a cluster.
10. **What objective does K-Means minimize?** The sum of squared distances from each point to its assigned cluster centroid (inertia).
11. **Why select K?** K is an input hyperparameter; the algorithm requires a cluster count and the app exposes diagnostics rather than claiming a universal answer.
12. **What is the elbow method?** Plot inertia across K and look for diminishing returns; the elbow is heuristic and can be ambiguous.
13. **What is silhouette score?** A measure comparing each point's within-cluster distance with its nearest alternative-cluster distance; values range from -1 to 1.
14. **Does a high silhouette guarantee useful business groups?** No. It is an internal geometric measure and does not evaluate commercial impact.
15. **Why scale features?** Distance-based methods can let large-unit features dominate; StandardScaler makes scale more comparable.
16. **What does StandardScaler do?** It subtracts each feature mean and divides by its standard deviation.
17. **Does scaling remove outliers?** No. Standard scaling is itself sensitive to outliers.
18. **How are missing values handled?** Selected features are median-imputed if enough valid observations exist; records missing every selected feature remain unassigned.
19. **How are duplicates handled?** They are counted and retained transparently; the app does not silently delete source records.
20. **Why can categorical features not enter K-Means directly?** K-Means uses numeric Euclidean distances; categories need an explicit encoding and careful distance interpretation.
21. **Are annual income and spending score mandatory?** No. The user chooses available numeric fields; column names are not prescribed.
22. **Why fixed random_state?** It supports reproducibility for the same data and software environment, though exact numerical behavior can still vary by library version.
23. **What is `n_init`?** The number of centroid initializations tried; the best objective solution is retained.
24. **What is PCA?** A linear dimensionality-reduction method that projects data onto directions of highest variance.
25. **Why use PCA in the dashboard?** To provide a two-dimensional visual projection of high-dimensional scaled records.
26. **Does PCA preserve all information?** No. Two components discard dimensions and may hide structure.
27. **What does a blank cluster label mean?** The row had no usable value across all selected features and was excluded from fitting.
28. **What is the role of CSRF tokens?** They help prevent another site from causing a user's browser to submit an unintended state-changing form.
29. **How is session isolation implemented?** A random workspace ID stored in the signed Flask session maps to a separate private workspace directory.
30. **Why not store upload data in a global variable?** Global mutable state can mix users and is not reliable across worker processes.
31. **Is the app production-ready?** No. It is designed for local education; it lacks authentication, workspace expiry, production deployment hardening and monitoring.
32. **What is overfitting and does it apply directly here?** Overfitting is fitting supervised training data too closely; this is unsupervised, but K-Means can still yield unstable or poorly generalizing partitions.
33. **How are cluster descriptions generated?** Cluster means are compared to overall medians and standard deviations; evidence is shown rather than fixed persona labels.
34. **Are business suggestions guaranteed outcomes?** No. Any recommendation is a hypothesis requiring domain review and testing.
35. **Why retain original fields in export?** It makes the result traceable to each uploaded record while adding a new cluster field.
36. **What happens after another upload?** Prior result files in that session are removed and the new dataset requires a fresh analysis.
37. **What is a constant feature?** A column with one unique nonmissing value; it contributes no clustering distinction.
38. **Why cap upload size and dimensions?** To reduce accidental resource exhaustion and keep local processing practical.
39. **What is a silhouette limitation in this app?** It can be computationally costly; calculation is skipped for more than 10,000 eligible records.
40. **How would you improve this project?** Add explicit duplicate controls, validated categorical encodings, alternative algorithms, workspace expiry, robust report export, and domain-tested recommendations.

# Algorithms and concepts

## K-Means

Given scaled observations `x_i` and K centroids `μ_j`, K-Means alternates assigning each point to its nearest centroid and updating each centroid to the mean of its assigned points. It minimizes within-cluster squared Euclidean distance:

`J = Σ(i=1..n) min(j=1..K) ||x_i − μ_j||²`

Here `n` is the number of eligible records, `K` is chosen by the user, and `||·||` is Euclidean distance. In the app, scikit-learn runs `KMeans(n_clusters=K, random_state=42, n_init=10)`. K-Means always returns a partition when the input is valid; it does not certify that these groups are natural or useful. It tends to work best for numeric, reasonably compact groups and is sensitive to outliers and feature choice.

**Intuition:** after scaling, suppose a customer has above-average visits and above-average order value. Their point is closer to similarly active/high-value records than to low-activity customers, so it can be assigned to that centroid.

## StandardScaler

For a feature with values `x`, StandardScaler transforms `z = (x − μ) / σ`, where `μ` is the training-column mean and `σ` is its standard deviation. This makes units comparable for distance calculations. It does not make data normal, eliminate outliers, or make inappropriate features appropriate.

## Median imputation

For each selected feature, missing cells are replaced by that feature's observed median. Median is less affected by extreme values than the mean. The app only imputes a feature when at least half its rows are valid; fully unusable features are rejected. Rows missing all selected features cannot be placed and remain unassigned.

## Inertia / elbow heuristic

Inertia is the K-Means objective `J` above. It decreases (or stays similar) as K grows, since more centroids can fit data more closely. Plotting inertia against K can show a bend where improvement begins to taper. The bend may be subjective; it is not a proof of the best business segmentation.

## Silhouette coefficient

For a record, let `a` be its mean distance to points in its own cluster and `b` the smallest mean distance to another cluster. The silhouette is `s = (b − a) / max(a,b)` for non-degenerate cases. It lies between -1 and 1: near 1 suggests separation, near 0 overlap, and negative values possible assignment issues. It depends on the selected features and distance space and does not measure commercial value. The app skips calculation for more than 10,000 eligible rows to keep request processing practical.

## Principal Component Analysis

PCA forms orthogonal linear combinations of scaled features. The first principal component captures the largest possible variance; the second captures the next largest subject to being perpendicular to the first. The dashboard plots the first two components. Projection can hide structure; axes are not original-unit measures, and visual separation in 2D is not definitive evidence of cluster quality.

## Metrics distinction

This is unsupervised clustering and has no known target label in the workflow. Classification accuracy and supervised train/test accuracy are therefore not appropriate. Silhouette and inertia are internal diagnostics, not prediction accuracy.

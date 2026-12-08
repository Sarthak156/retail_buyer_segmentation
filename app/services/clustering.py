import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

class AnalysisError(ValueError):
    pass


def run_clustering(df, features, k, seed=42):
    if not features or len(features) < 2:
        raise AnalysisError('Choose at least two numeric features for meaningful segmentation.')
    missing_cols = [c for c in features if c not in df.columns]
    if missing_cols:
        raise AnalysisError('One or more selected features are no longer available.')
    if not isinstance(k, int) or k < 2 or k > 10:
        raise AnalysisError('Choose between 2 and 10 clusters.')
    numeric = pd.DataFrame(index=df.index)
    for col in features:
        numeric[col] = pd.to_numeric(df[col], errors='coerce').replace([np.inf, -np.inf], np.nan)
    # Refuse an unusable feature and excessive missingness rather than masking bad inputs.
    bad = [c for c in features if numeric[c].notna().sum() < max(2, int(len(df) * .5))]
    if bad:
        raise AnalysisError('Selected feature(s) have more than 50% missing or invalid values: ' + ', '.join(bad))
    variable = [c for c in features if numeric[c].nunique(dropna=True) > 1]
    removed_constant = [c for c in features if c not in variable]
    if len(variable) < 2:
        raise AnalysisError('At least two selected features must contain varying numeric values.')
    features = variable
    eligible = numeric[features].notna().any(axis=1)
    X = numeric.loc[eligible, features]
    if len(X) <= k:
        raise AnalysisError(f'Need more than {k} eligible records; found {len(X)}.')
    imputer = SimpleImputer(strategy='median')
    X_imp = imputer.fit_transform(X)
    if np.unique(X_imp, axis=0).shape[0] < k:
        raise AnalysisError('There are fewer distinct feature profiles than requested clusters.')
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_imp)
    model = KMeans(n_clusters=k, random_state=seed, n_init=10)
    labels = model.fit_predict(X_scaled)
    distinct_labels = np.unique(labels)
    if len(distinct_labels) < 2:
        raise AnalysisError('K-Means produced a degenerate solution. Try a different cluster count or features.')
    score = None
    if len(distinct_labels) > 1 and len(X_scaled) > len(distinct_labels) and len(X_scaled) <= 10_000:
        score = float(silhouette_score(X_scaled, labels, random_state=seed))
    out = df.copy()
    out['Cluster'] = pd.Series(pd.NA, index=out.index, dtype='Int64')
    out.loc[eligible, 'Cluster'] = labels
    sizes = pd.Series(labels).value_counts().sort_index()
    cluster_summary = pd.DataFrame({'Cluster': sizes.index.astype(int), 'Customers': sizes.values})
    cluster_summary['Percentage'] = (cluster_summary['Customers'] / len(labels) * 100).round(2)
    means = pd.DataFrame(X_imp, columns=features).assign(Cluster=labels).groupby('Cluster').mean().round(3)
    # Evidence-led descriptions: compare each cluster mean to overall median and standard deviation.
    overall = pd.DataFrame(X_imp, columns=features).median()
    spread = pd.DataFrame(X_imp, columns=features).std(ddof=0).replace(0, 1)
    profiles = {}
    for cluster, row in means.iterrows():
        evidence = []
        for feature in features:
            delta = (row[feature] - overall[feature]) / (spread[feature] or 1)
            if abs(delta) >= .35:
                direction = 'above' if delta > 0 else 'below'
                evidence.append(f'{direction} typical {feature} ({row[feature]:g} vs median {overall[feature]:g})')
        profiles[int(cluster)] = evidence or ['Values are close to the overall median on the selected features.']
    # Search elbow/silhouette diagnostics within valid bounds.
    max_k = min(8, len(X_scaled) - 1, np.unique(X_scaled, axis=0).shape[0])
    diagnostics = []
    if max_k >= 2:
        for candidate in range(2, max_k + 1):
            km = KMeans(n_clusters=candidate, random_state=seed, n_init=10).fit(X_scaled)
            sil = None
            if len(np.unique(km.labels_)) > 1 and len(X_scaled) <= 10_000:
                sil = float(silhouette_score(X_scaled, km.labels_, random_state=seed))
            diagnostics.append({'k': candidate, 'inertia': float(km.inertia_), 'silhouette': sil})
    pca_data = None
    if len(features) >= 2 and len(X_scaled) >= 2:
        coords = PCA(n_components=2, random_state=seed).fit_transform(X_scaled)
        pca_data = [{'x': round(float(x), 4), 'y': round(float(y), 4), 'cluster': int(label)} for x,y,label in zip(coords[:,0], coords[:,1], labels)]
    return {'assigned': out, 'features': features, 'k': k, 'score': score, 'summary': cluster_summary,
            'means': means, 'profiles': profiles, 'diagnostics': diagnostics, 'pca': pca_data,
            'eligible_count': int(eligible.sum()), 'excluded_count': int((~eligible).sum()),
            'preprocessing': {'imputation': 'Median per selected feature', 'scaling': 'StandardScaler',
                              'excluded_rows': int((~eligible).sum()), 'constant_features_removed': removed_constant}}

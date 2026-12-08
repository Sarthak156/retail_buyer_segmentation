import numpy as np
import pandas as pd


def build_eda(df, sample_limit=1000):
    numeric = df.select_dtypes(include=[np.number]).copy()
    # Include numeric-looking text columns if parsing yields sufficient valid values.
    for col in df.select_dtypes(exclude=[np.number]).columns:
        converted = pd.to_numeric(df[col], errors='coerce')
        if converted.notna().sum() >= max(2, int(df[col].notna().sum() * .8)) and converted.notna().sum() > 0:
            numeric[col] = converted
    numeric = numeric.replace([np.inf, -np.inf], np.nan)
    summaries=[]
    for col in numeric.columns:
        values=numeric[col].dropna()
        if len(values):
            q1,q3=values.quantile([.25,.75])
            iqr=q3-q1
            summaries.append({'feature':str(col),'count':int(values.size),'mean':float(values.mean()),'median':float(values.median()),'outliers':int(((values < q1-1.5*iqr)|(values > q3+1.5*iqr)).sum())})
    corr=numeric.corr().fillna(0).round(3) if len(numeric.columns) else pd.DataFrame()
    sampled=numeric.sample(min(len(numeric),sample_limit),random_state=42) if len(numeric) else numeric
    scatter=[]
    if len(numeric.columns)>=2 and len(sampled):
        a,b=numeric.columns[:2]
        for x,y in zip(sampled[a],sampled[b]):
            if pd.notna(x) and pd.notna(y): scatter.append({'x':float(x),'y':float(y)})
    distributions={}
    for col in numeric.columns[:12]:
        values=numeric[col].dropna()
        distributions[str(col)]=[float(v) for v in values.sample(min(len(values),sample_limit),random_state=42)]
    return {'features':[str(c) for c in numeric.columns], 'correlation':{'labels':[str(c) for c in corr.columns],'z':corr.values.tolist()},
            'outliers':summaries,'distributions':distributions,'scatter':scatter,
            'scatter_labels':[str(c) for c in numeric.columns[:2]]}

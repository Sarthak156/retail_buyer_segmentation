from flask import Blueprint, flash, redirect, render_template, request, url_for
import json
import pandas as pd
from retail_buyer_app.services.clustering import run_clustering, AnalysisError
from retail_buyer_app.services.data_loader import quality_report
from retail_buyer_app.services.eda import build_eda
from retail_buyer_app.utils.session_store import data_path, load_state, save_state, result_path, summary_path, workspace, require_csrf
analysis_bp = Blueprint('analysis', __name__)

@analysis_bp.get('/analysis')
def analysis():
    state = load_state()
    if not state or not data_path().exists():
        flash('Upload a dataset first.', 'error')
        return redirect(url_for('upload.upload'))
    df = pd.read_csv(data_path())
    stats = df.describe(include='all').fillna('').round(3).to_dict()
    stat_names = list(dict.fromkeys(key for values in stats.values() for key in values.keys()))
    eda = build_eda(df)
    return render_template('analysis.html', state=state, stats=stats, stat_names=stat_names, quality=quality_report(df), eda=eda)

@analysis_bp.route('/segment', methods=['GET','POST'])
def segment():
    state = load_state()
    if not state or not data_path().exists():
        flash('Upload a dataset first.', 'error')
        return redirect(url_for('upload.upload'))
    if request.method == 'GET':
        numeric = state.get('features', [])
        suggested = [c for c in numeric if any(word in c.lower() for word in ('income','spend','purchase','order','frequency','amount','sales','age'))]
        defaults = suggested[:5] if len(suggested) >= 2 else numeric[:min(5,len(numeric))]
        return render_template('configure.html', state=state, features=numeric, defaults=defaults)
    if not require_csrf(request):
        flash('Security token expired. Refresh and try again.', 'error')
        return redirect(url_for('analysis.segment'))
    features = request.form.getlist('features')
    try:
        k = int(request.form.get('clusters','3'))
        df = pd.read_csv(data_path())
        result = run_clustering(df, features, k)
    except (ValueError, AnalysisError) as exc:
        flash(str(exc), 'error')
        return redirect(url_for('analysis.segment'))
    result['assigned'].to_csv(result_path(), index=False)
    result['summary'].to_csv(summary_path(), index=False)
    serial = {key: val for key,val in result.items() if key not in ('assigned','summary','means')}
    serial['means'] = result['means'].reset_index().to_dict('records')
    serial['profiles'] = {str(k): v for k,v in result['profiles'].items()}
    serial['summary'] = result['summary'].to_dict('records')
    (workspace() / 'result.json').write_text(json.dumps(serial, default=str), encoding='utf-8')
    state.update({'result_ready': True, 'selected_features': result['features'], 'cluster_count': k})
    save_state(state)
    return redirect(url_for('analysis.dashboard'))

@analysis_bp.get('/dashboard')
def dashboard():
    state = load_state()
    path = workspace() / 'result.json'
    if not state.get('result_ready') or not path.exists():
        flash('Configure and run segmentation to view results.', 'error')
        return redirect(url_for('analysis.segment'))
    result = json.loads(path.read_text(encoding='utf-8'))
    df = pd.read_csv(result_path()).fillna('')
    cluster_filter = request.args.get('cluster', 'all')
    if cluster_filter != 'all':
        df = df[df['Cluster'].astype(str) == cluster_filter]
    records = df.head(500).to_dict('records')
    return render_template('dashboard.html', state=state, result=result, records=records, cluster_filter=cluster_filter,
                           total_rows=len(pd.read_csv(result_path())), table_columns=pd.read_csv(result_path()).columns.tolist())

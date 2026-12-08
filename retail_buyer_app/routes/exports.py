from flask import Blueprint, abort, send_file
from retail_buyer_app.utils.session_store import load_state, result_path, summary_path, workspace
exports_bp = Blueprint('exports', __name__)

@exports_bp.get('/export/<kind>')
def export(kind):
    state = load_state()
    if not state.get('result_ready'):
        abort(404)
    files = {'customers': (result_path(), 'segmented_customers.csv'), 'summary': (summary_path(), 'cluster_summary.csv')}
    if kind not in files:
        abort(404)
    path, download = files[kind]
    if not path.exists(): abort(404)
    return send_file(path, as_attachment=True, download_name=download, mimetype='text/csv')

@exports_bp.get('/export/quality.csv')
def export_quality():
    state = load_state()
    if not state.get('quality'): abort(404)
    import pandas as pd
    rows=[]
    q=state['quality']
    for column, dtype in q['dtypes'].items():
        rows.append({'item':column,'dtype':dtype,'missing':q['missing_by_column'].get(column,0),'constant':column in q['constant_columns'],'duplicates_in_dataset':q['duplicates']})
    out=workspace()/'quality_report.csv'
    pd.DataFrame(rows).to_csv(out,index=False)
    return send_file(out,as_attachment=True,download_name='data_quality_report.csv',mimetype='text/csv')

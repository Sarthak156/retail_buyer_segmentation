from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
import pandas as pd
from retail_buyer_app.services.data_loader import read_csv_bytes, quality_report, DataValidationError
from retail_buyer_app.utils.session_store import data_path, load_state, save_state, require_csrf
upload_bp = Blueprint('upload', __name__)

@upload_bp.route('/upload', methods=['GET','POST'])
def upload():
    if request.method == 'GET':
        limit_mb = current_app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024)
        return render_template('upload.html', max_upload_mb=limit_mb)
    if not require_csrf(request):
        flash('Security token expired. Refresh the page and try again.', 'error')
        return redirect(url_for('upload.upload'))
    file = request.files.get('dataset')
    if not file or not file.filename:
        flash('Choose a CSV file to upload.', 'error')
        return redirect(url_for('upload.upload'))
    if not file.filename.lower().endswith('.csv'):
        flash('Only .csv files are supported.', 'error')
        return redirect(url_for('upload.upload'))
    raw = file.read(current_app.config['MAX_CONTENT_LENGTH'] + 1)
    if len(raw) > current_app.config['MAX_CONTENT_LENGTH']:
        limit_mb = current_app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024)
        flash(f'File exceeds the {limit_mb} MB limit.', 'error')
        return redirect(url_for('upload.upload'))
    try:
        df = read_csv_bytes(raw, current_app.config['MAX_ROWS'], current_app.config['MAX_COLUMNS'])
    except DataValidationError as exc:
        flash(str(exc), 'error')
        return redirect(url_for('upload.upload'))
    # New upload atomically replaces this workspace and invalidates old analysis.
    folder = data_path().parent
    for name in ('results.csv','cluster_summary.csv','result.json'):
        (folder / name).unlink(missing_ok=True)
    try:
        data_path().write_bytes(raw)
    except OSError:
        flash('The workspace could not store this upload. Try a smaller CSV.', 'error')
        return redirect(url_for('upload.upload'))
    quality = quality_report(df)
    state = {'filename': file.filename[:120], 'quality': quality, 'features': quality['numeric_candidates'], 'result_ready': False}
    save_state(state)
    flash('Dataset loaded. Review quality checks and choose features to continue.', 'success')
    return redirect(url_for('upload.preview'))

@upload_bp.get('/preview')
def preview():
    state = load_state()
    if not state or not data_path().exists():
        flash('Upload a dataset to begin.', 'error')
        return redirect(url_for('upload.upload'))
    df = pd.read_csv(data_path())
    return render_template('preview.html', state=state, columns=df.columns.tolist(), rows=df.head(10).fillna('').to_dict('records'))

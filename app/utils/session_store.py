import json, os
from pathlib import Path
from flask import current_app, session


def workspace():
    folder = Path(current_app.config['UPLOAD_FOLDER']) / session['workspace_id']
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def state_path():
    return workspace() / 'state.json'


def load_state():
    path = state_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, OSError):
        return {}


def save_state(data):
    state_path().write_text(json.dumps(data, ensure_ascii=False, default=str), encoding='utf-8')


def data_path():
    return workspace() / 'uploaded.csv'


def result_path():
    return workspace() / 'results.csv'


def summary_path():
    return workspace() / 'cluster_summary.csv'


def require_csrf(request):
    from hmac import compare_digest
    token = request.form.get('csrf_token', '')
    return bool(token and compare_digest(token, session.get('csrf_token', '')))

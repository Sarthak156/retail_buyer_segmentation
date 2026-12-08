import os
import secrets
from flask import Flask, session
from app.routes.main import main_bp
from app.routes.upload import upload_bp
from app.routes.analysis import analysis_bp
from app.routes.exports import exports_bp


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY') or secrets.token_hex(32),
        MAX_CONTENT_LENGTH=16 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        UPLOAD_FOLDER=os.path.join(app.instance_path, 'workspaces'),
        MAX_ROWS=100_000,
        MAX_COLUMNS=200,
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.register_blueprint(main_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(exports_bp)

    @app.before_request
    def ensure_workspace():
        if 'workspace_id' not in session:
            import secrets
            session['workspace_id'] = secrets.token_urlsafe(18)
            session['csrf_token'] = secrets.token_urlsafe(24)

    @app.context_processor
    def inject_globals():
        return {'csrf_token': session.get('csrf_token', '')}

    @app.errorhandler(413)
    def too_large(_error):
        from flask import render_template
        return render_template('error.html', title='File too large', message='Please upload a CSV smaller than 16 MB.'), 413

    return app

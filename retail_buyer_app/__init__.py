import os
import secrets
import tempfile
from flask import Flask, session
from retail_buyer_app.routes.main import main_bp
from retail_buyer_app.routes.upload import upload_bp
from retail_buyer_app.routes.analysis import analysis_bp
from retail_buyer_app.routes.exports import exports_bp


def _is_vercel(app):
    root_path = app.root_path.replace('\\', '/')
    return any(
        os.environ.get(name)
        for name in ('VERCEL', 'VERCEL_ENV', 'VERCEL_URL')
    ) or root_path == '/var/task' or root_path.startswith('/var/task/')


def create_app(test_config=None):
    static_folder = os.path.abspath(
        os.path.join(os.path.dirname(__file__), '..', 'public', 'static')
    )
    app = Flask(
        __name__,
        instance_relative_config=True,
        static_folder=static_folder,
        static_url_path='/static',
    )
    is_vercel = _is_vercel(app)
    is_render = any(
        os.environ.get(name)
        for name in ('RENDER', 'RENDER_EXTERNAL_URL')
    )
    is_deployed = is_vercel or is_render
    upload_limit = 4 * 1024 * 1024 if is_vercel else 16 * 1024 * 1024
    secret_key = os.environ.get('SECRET_KEY')
    if is_vercel and not secret_key and not test_config:
        raise RuntimeError(
            'SECRET_KEY is required when deploying to Vercel. '
            'Add it to the Vercel project environment variables.'
        )
    if is_render and not secret_key:
        app.logger.warning(
            'SECRET_KEY is not set on Render; using a temporary process key. '
            'Set SECRET_KEY in the service environment to preserve sessions across restarts.'
        )
    app.config.from_mapping(
        SECRET_KEY=secret_key or secrets.token_hex(32),
        MAX_CONTENT_LENGTH=upload_limit,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=is_deployed,
        UPLOAD_FOLDER=(
            os.path.join(tempfile.gettempdir(), 'retail-buyer-segmentation', 'workspaces')
            if is_vercel
            else os.path.join(app.instance_path, 'workspaces')
        ),
        MAX_ROWS=100_000,
        MAX_COLUMNS=200,
    )
    if test_config:
        app.config.update(test_config)
    if not is_vercel:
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
        limit_mb = app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024)
        return render_template(
            'error.html',
            title='File too large',
            message=f'Please upload a CSV no larger than {limit_mb} MB.',
        ), 413

    return app

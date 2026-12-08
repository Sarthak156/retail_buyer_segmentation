import io
import os
import tempfile
from types import SimpleNamespace
import pandas as pd
import pytest
from app import app as render_app
from retail_buyer_app import create_app, _is_vercel
from retail_buyer_app.services.data_loader import read_csv_bytes, quality_report, DataValidationError
from retail_buyer_app.services.clustering import run_clustering, AnalysisError

@pytest.fixture
def app(tmp_path):
    return create_app({'TESTING': True, 'SECRET_KEY':'test-secret', 'UPLOAD_FOLDER':str(tmp_path/'workspaces'), 'MAX_CONTENT_LENGTH':1024*1024})

@pytest.fixture
def client(app): return app.test_client()

def test_csv_validation_and_quality():
    df=read_csv_bytes(b'a,b,category\n1,,x\n2,4,y\n2,4,y\n')
    q=quality_report(df)
    assert q['rows']==3 and q['duplicates']==1 and q['missing_total']==1
    assert 'a' in q['numeric_candidates']

def test_empty_and_malformed_csv_rejection():
    with pytest.raises(DataValidationError): read_csv_bytes(b'')
    with pytest.raises(DataValidationError): read_csv_bytes(b'a,b\n1,2,3\n')
    with pytest.raises(DataValidationError): read_csv_bytes(b'a,b\n,\n')

def test_health_route(client):
    assert client.get('/healthz').status_code == 200
    assert client.get('/healthz').get_json() == {'status': 'ok'}

def test_root_render_entrypoint(client):
    response = render_app.test_client().get('/healthz')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'ok'}

def test_static_assets_are_served(client):
    assert client.get('/static/css/style.css').status_code == 200
    assert client.get('/static/js/app.js').status_code == 200
    assert client.get('/static/sample_customers.csv').status_code == 200

def test_vercel_configuration_uses_writable_temp_storage(monkeypatch):
    monkeypatch.delenv('VERCEL', raising=False)
    monkeypatch.delenv('VERCEL_ENV', raising=False)
    monkeypatch.delenv('VERCEL_URL', raising=False)
    monkeypatch.setenv('SECRET_KEY', 'deployment-test-secret')
    assert _is_vercel(SimpleNamespace(root_path='/var/task/app')) is True
    monkeypatch.setenv('VERCEL_ENV', 'production')
    app = create_app({'TESTING': True})
    assert app.config['UPLOAD_FOLDER'] == os.path.join(
        tempfile.gettempdir(), 'retail-buyer-segmentation', 'workspaces'
    )
    assert app.config['MAX_CONTENT_LENGTH'] == 4 * 1024 * 1024
    assert app.config['SESSION_COOKIE_SECURE'] is True
    assert b'Maximum 4 MB' in app.test_client().get('/upload').data

def test_render_without_secret_generates_key_and_uses_secure_cookie(monkeypatch, caplog):
    monkeypatch.setenv('RENDER', 'true')
    monkeypatch.delenv('SECRET_KEY', raising=False)
    app = create_app()
    assert len(app.config['SECRET_KEY']) == 64
    assert app.config['SESSION_COOKIE_SECURE'] is True
    assert 'temporary process key' in caplog.text

def test_vercel_requires_configured_secret(monkeypatch):
    monkeypatch.setenv('VERCEL_ENV', 'production')
    monkeypatch.delenv('SECRET_KEY', raising=False)
    with pytest.raises(RuntimeError, match='SECRET_KEY is required when deploying to Vercel'):
        create_app()

def test_oversize_upload_message_uses_configured_limit(client):
    response = client.post(
        '/upload',
        data={'dataset': (io.BytesIO(b'x' * (1024 * 1024 + 1)), 'large.csv')},
        content_type='multipart/form-data',
    )
    assert response.status_code == 413
    assert b'1 MB' in response.data

def test_constant_and_categorical_detection():
    q=quality_report(pd.DataFrame({'constant':[1,1,1], 'kind':['a','b','c'], 'numtext':['1','2','3']}))
    assert q['constant_columns']==['constant']
    assert 'kind' not in q['numeric_candidates'] and 'numtext' in q['numeric_candidates']

def test_successful_clustering_and_exports():
    df=pd.DataFrame({'spend':[1,2,3,10,11,12,20,21,22], 'visits':[2,1,3,10,11,9,20,19,22], 'segment':['a']*9})
    result=run_clustering(df,['spend','visits'],3)
    assert result['assigned']['Cluster'].notna().all()
    assert result['summary']['Customers'].sum()==len(df)
    assert len(result['summary'])==3
    assert set(result['assigned']['Cluster'].unique())=={0,1,2}

def test_invalid_k_and_too_few_records():
    df=pd.DataFrame({'a':[1,2,3], 'b':[3,2,1]})
    with pytest.raises(AnalysisError): run_clustering(df,['a','b'],1)
    with pytest.raises(AnalysisError): run_clustering(df,['a','b'],3)

def test_missing_infinite_and_high_missing():
    df=pd.DataFrame({'a':[1,2,None,10,11,12], 'b':[4,5,6,7,8,9]})
    result=run_clustering(df,['a','b'],2)
    assert result['assigned']['Cluster'].notna().all()
    bad=pd.DataFrame({'a':[1,None,None,None,None,None], 'b':[1,2,3,4,5,6]})
    with pytest.raises(AnalysisError): run_clustering(bad,['a','b'],2)

def _csrf(client):
    client.get('/upload')  # initialize browser session and CSRF token
    with client.session_transaction() as sess: return sess['csrf_token']

def test_routes_upload_workflow_isolation_and_exports(client):
    assert client.get('/').status_code==200
    assert client.get('/about').status_code==200
    response=client.post('/upload',data={'csrf_token':_csrf(client),'dataset':(io.BytesIO(b'id,a,b\n1,1,10\n2,2,11\n3,9,20\n4,10,21\n5,11,22\n6,12,23\n'),'my-data.csv')},content_type='multipart/form-data',follow_redirects=True)
    assert response.status_code==200 and b'Dataset overview' in response.data
    assert client.get('/analysis').status_code==200
    token=_csrf(client)
    response=client.post('/segment',data={'csrf_token':token,'features':['a','b'],'clusters':'2'},follow_redirects=True)
    assert response.status_code==200 and b'Segmentation results' in response.data
    csv=client.get('/export/customers')
    assert csv.status_code==200 and b'Cluster' in csv.data
    assert client.get('/export/summary').status_code==200
    assert client.get('/export/quality.csv').status_code==200
    # independent browser session must not access previous session result
    other=client.application.test_client()
    assert other.get('/dashboard',follow_redirects=True).status_code==200
    assert b'Upload a dataset' in other.get('/dashboard',follow_redirects=True).data

def test_invalid_extension_and_csrf(client):
    response=client.post('/upload',data={'csrf_token':_csrf(client),'dataset':(io.BytesIO(b'x\n1\n'),'bad.txt')},content_type='multipart/form-data',follow_redirects=True)
    assert b'Only .csv' in response.data
    response=client.post('/upload',data={'csrf_token':'wrong','dataset':(io.BytesIO(b'x\n1\n'),'bad.csv')},content_type='multipart/form-data',follow_redirects=True)
    assert b'Security token expired' in response.data

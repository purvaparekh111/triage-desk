import pytest
from fastapi.testclient import TestClient
import local_app as module
@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(module,'DB',tmp_path/'test.db')
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    return TestClient(module.app)
def issue(client,title='Checkout crash'):
    return client.post('/api/issues',json={'title':title,'description':'Fictional checkout returns 500 error.'})
def test_home(client): assert client.get('/').status_code==200
def test_create(client):
    r=issue(client); assert r.status_code==201 and r.json()['analysis']['severity']=='high'
def test_validation(client): assert client.post('/api/issues',json={'title':'x','description':'x'}).status_code==422
def test_requires_approval(client):
    i=issue(client).json()['id']; assert client.post(f'/api/issues/{i}/resolve',json={'note':'Fixed issue'}).status_code==409
def test_lifecycle(client):
    i=issue(client).json()['id']; assert client.post(f'/api/issues/{i}/approve',json={'note':'Reviewed proposal'}).json()['status']=='approved'
    r=client.post(f'/api/issues/{i}/resolve',json={'note':'Regression test passed'}); assert r.json()['resolution']=='Regression test passed'
    assert [e['action'] for e in client.get(f'/api/issues/{i}/events').json()]==['proposed','approve','resolve']
def test_reject(client):
    i=issue(client).json()['id']; assert client.post(f'/api/issues/{i}/reject',json={'note':'Need more evidence'}).json()['status']=='rejected'
    assert client.post(f'/api/issues/{i}/approve',json={'note':'Reviewed again'}).status_code==409
def test_missing(client): assert client.get('/api/issues/999/events').status_code==404
def test_persist(client):
    issue(client); assert len(client.get('/api/issues').json())==1
def test_severity(client): assert issue(client,'Credential leak').json()['analysis']['severity']=='critical'
def test_whitespace_note(client):
    i=issue(client).json()['id']; assert client.post(f'/api/issues/{i}/approve',json={'note':'     '}).status_code==422
def test_provider_failure(client,monkeypatch):
    import httpx
    monkeypatch.setenv('OPENAI_API_KEY','fake')
    def fail(*a,**kw): raise httpx.ConnectError('offline')
    monkeypatch.setattr(module.httpx,'post',fail)
    assert issue(client).json()['analysis']['mode']=='rules-fallback'


def test_frontend_assets(client):
    html=client.get('/').text
    for path,media in [('/assets/local.css','text/css'),('/assets/local.js','application/javascript')]:
        assert path in html
        response=client.get(path)
        assert response.status_code==200 and media in response.headers['content-type'] and response.content

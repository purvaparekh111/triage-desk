from fastapi.testclient import TestClient
from app import app
client=TestClient(app)
def test_home(): assert client.get('/').status_code==200
def test_health(): assert client.get('/api/health').json()['mode']=='browser-local'
def submit(title='Checkout crash',description='Fictional checkout returns 500 error'):
    return client.post('/api/analyze',json={'title':title,'description':description})
def review(status,action,note='Reviewed demo issue'):
    return client.post('/api/review',json={'status':status,'action':action,'note':note})
def test_high(): assert submit().json()['analysis']['severity']=='high'
def test_critical(): assert submit('Credential leak').json()['analysis']['severity']=='critical'
def test_low(): assert submit('Button alignment','Fictional button overlaps label').json()['analysis']['severity']=='low'
def test_whitespace(): assert submit('   ','          ').status_code==422
def test_approval(): assert review('proposed','approve').json()['status']=='approved'
def test_resolution(): assert review('approved','resolve').json()['status']=='resolved'
def test_no_skip(): assert review('proposed','resolve').status_code==409
def test_rejection_terminal(): assert review('rejected','approve').status_code==409
def test_note(): assert review('proposed','approve','     ').status_code==422
def test_no_shared_api(): assert client.get('/api/issues').status_code==404
def test_hosted_ignores_key(monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY','fake')
    assert submit().json()['analysis']['mode']=='rules'


def test_frontend_assets():
    html=client.get('/').text
    for path,media in [('/assets/hosted.css','text/css'),('/assets/hosted.js','application/javascript')]:
        assert path in html
        response=client.get(path)
        assert response.status_code==200 and media in response.headers['content-type'] and response.content

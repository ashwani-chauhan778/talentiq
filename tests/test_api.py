import os,sys,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
os.environ['MATCH_MODE']='lexical'
from fastapi.testclient import TestClient
from docx import Document
from main import app
client=TestClient(app)
def test_match():
    d=Document();d.add_paragraph('Python SQL Docker');b=io.BytesIO();d.save(b)
    r=client.post('/api/v1/match',files={'file':('sample.docx',b.getvalue())},data={'job_title':'Engineer','job_description':'Required Skills:\nPython, TensorFlow\nPreferred Skills:\nDocker'})
    assert r.status_code==200,r.text
    data=r.json()['data'];assert data['skill_gap_analysis']['skill_gaps']['required']==['tensorflow'];assert data['required_skill_coverage']['coverage']==50
    assert client.post('/api/v1/coach',json={'report':data,'question':'TensorFlow'}).json()['sources']
def test_bad_file():
    assert client.post('/api/v1/resume/upload',files={'file':('bad.txt',b'x')}).status_code==415

def test_accounts(tmp_path,monkeypatch):
    monkeypatch.setenv('TALENTIQ_DB',str(tmp_path/'test.db'))
    a={'username':'testuser','password':'testpassword123'}
    assert client.post('/api/v1/register',json=a).status_code==201
    token=client.post('/api/v1/login',json=a).json()['token'];h={'Authorization':'Bearer '+token}
    assert client.get('/api/v1/reports').status_code==401
    rid=client.post('/api/v1/reports',json={'data':{'job_title':'Test'}},headers=h).json()['id']
    assert len(client.get('/api/v1/reports',headers=h).json())==1
    assert client.delete(f'/api/v1/reports/{rid}',headers=h).status_code==200

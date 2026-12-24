"""Integration tests use a separate temporary SQLite database."""
import os
import pytest

@pytest.fixture
def client(tmp_path,monkeypatch):
    import backend.database as db
    monkeypatch.setattr(db,'DB_PATH',tmp_path/'test.db')
    monkeypatch.setenv('JWT_SECRET_KEY', 'academic-planner-test-only-secret-2026-123456789')
    from backend.app import create_app
    return create_app({'TESTING':True}).test_client()


def request_with_token(client,user='alice',password='secret123'):
    client.post('/api/register',json={'username':user,'password':password})
    token=client.post('/api/login',json={'username':user,'password':password}).json['access_token']
    return {'Authorization':'Bearer '+token}


def test_health_register_login(client):
    assert client.get('/api/health').json['status']=='ok'
    h=request_with_token(client)
    assert client.get('/api/profile',headers=h).json['username']=='alice'
    assert client.get('/api/profile').status_code==401


def test_course_task_crud_and_isolation(client):
    a=request_with_token(client,'alice')
    b=request_with_token(client,'bob')
    cr=client.post('/api/courses',headers=a,json={'course_name':'OS','course_code':'OS1'})
    assert cr.status_code==201
    cid=cr.json['id']
    assert client.get('/api/courses',headers=b).json==[]
    payload={'course_id':cid,'title':'Lab','task_type':'Assignment','due_date':'2030-01-01',
             'importance':5,'estimated_hours':3}
    assert client.post('/api/tasks',headers=b,json=payload).status_code==404
    tr=client.post('/api/tasks',headers=a,json=payload)
    assert tr.status_code==201
    tid=tr.json['task_id']
    assert client.get(f'/api/tasks/{tid}',headers=b).status_code==404
    assert client.put(f'/api/tasks/{tid}',headers=a,json={'status':'in_progress'}).status_code==200
    assert client.get(f'/api/tasks/{tid}',headers=a).json['status']=='in_progress'
    assert client.delete(f'/api/tasks/{tid}',headers=b).status_code==404
    assert client.delete(f'/api/tasks/{tid}',headers=a).status_code==200


def test_dependencies_and_schedule(client):
    a=request_with_token(client)
    cid=client.post('/api/courses',headers=a,json={'course_name':'OS','course_code':'OS1'}).json['id']
    ids=[]
    for name in ('First','Second'):
        result=client.post('/api/tasks',headers=a,json={
            'course_id':cid,'title':name,'due_date':'2030-01-01','importance':3,
            'estimated_hours':2,'task_type':'Assignment'})
        ids.append(result.json['task_id'])
    first,second=ids
    assert client.post(f'/api/tasks/{second}/dependencies',headers=a,json={'depends_on_id':first}).status_code==201
    assert client.post(f'/api/tasks/{first}/dependencies',headers=a,json={'depends_on_id':second}).status_code==409
    assert client.put(f'/api/tasks/{second}',headers=a,json={'status':'completed'}).status_code==409
    assert client.post('/api/availability',headers=a,json={'study_date':'2030-01-01','available_hours':4}).status_code==201
    assert 'schedule' in client.get('/api/schedule',headers=a).json

def test_token_security(client):
    import jwt
    from datetime import datetime, timedelta, timezone
    from backend.auth import jwt_secret
    h=request_with_token(client)
    claims=jwt.decode(h['Authorization'][7:],jwt_secret(),algorithms=['HS256'])
    assert {'sub','iat','exp','role'} <= claims.keys()
    assert client.post('/api/login',json={'username':'alice','password':'wrong'}).status_code==401
    assert client.post('/api/register',json={'username':'alice','password':'secret123'}).status_code==409
    claims['exp']=datetime.now(timezone.utc)-timedelta(seconds=1)
    expired=jwt.encode(claims,jwt_secret(),algorithm='HS256')
    claims['exp']=datetime.now(timezone.utc)+timedelta(minutes=5)
    forged=jwt.encode(claims,'wrong-signature-key-not-for-use-123',algorithm='HS256')
    for token in ('invalid',expired,forged):
        assert client.get('/api/profile',headers={'Authorization':'Bearer '+token}).status_code==401

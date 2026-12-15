import os
os.environ['DATABASE_URL']='sqlite+pysqlite:///:memory:'
import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.db import Base,get_db,Admin
from app.main import app,passwords
from app.config import settings
@pytest.fixture
def clients():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine);factory=sessionmaker(engine,expire_on_commit=False)
    def dependency():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=dependency
    with factory() as db:
        db.add(Admin(username='author',password_hash=passwords.hash('test-password-123')));db.commit()
    previous=settings.admin_username
    settings.admin_username='author'
    yield TestClient(app),TestClient(app)
    settings.admin_username=previous
    app.dependency_overrides.clear();engine.dispose()
def headers(client):return {'origin':settings.public_origin,'x-csrf-token':client.get('/api/session').json()['csrf_token']}

@pytest.mark.parametrize('username,password',[('wrong','test-password-123'),('author','wrong'),('wrong','wrong')])
def test_invalid_login(clients,username,password):
    a,_=clients
    r=a.post('/api/admin/login',headers=headers(a),json={'username':username,'password':password})
    assert r.status_code==401
    assert r.json()['detail']=='密码或者用户名错误'
def test_comment_permissions(clients):
    a,b=clients;h=headers(a)
    assert a.post('/api/topics/01/comments',json={'nickname':'小明','content':'测试'}).status_code==403
    r=a.post('/api/topics/01/comments',headers=h,json={'nickname':'小明','content':'测试'});assert r.status_code==201
    cid=r.json()['id'];assert a.get('/api/topics/01/comments').json()['total']==1
    assert b.delete('/api/comments/'+cid,headers=headers(b)).status_code==403
    assert a.post('/api/topics/01/comments',headers=h,json={'nickname':'小明','content':'重复'}).status_code==429
    assert a.delete('/api/comments/'+cid,headers=h).status_code==204
    assert a.get('/api/topics/01/comments').json()['total']==0
def test_author_reply_and_rotation(clients):
    a,b=clients;h=headers(a)
    cid=a.post('/api/topics/01/comments',headers=h,json={'nickname':'访客','content':'请问'}).json()['id']
    bh=headers(b)
    assert b.post('/api/comments/'+cid+'/reply',headers=bh,json={'nickname':'作者','content':'回复'}).status_code==403
    login=b.post('/api/admin/login',headers=bh,json={'username':'author','password':'test-password-123'});assert login.status_code==200
    bh['x-csrf-token']=login.json()['csrf_token']
    assert b.post('/api/comments/'+cid+'/reply',headers=bh,json={'nickname':'伪造名字','content':'答复'}).status_code==201
    assert a.get('/api/topics/01/comments').json()['items'][0]['replies'][0]['author'] is True
    assert b.post('/api/comments/'+cid+'/visibility?hidden=true',headers=bh).status_code==200
    assert a.get('/api/topics/01/comments').json()['total']==0
    assert b.post('/api/admin/logout',headers=bh).status_code==200
    assert b.post('/api/comments/'+cid+'/reply',headers=bh,json={'nickname':'作者','content':'回复'}).status_code==403

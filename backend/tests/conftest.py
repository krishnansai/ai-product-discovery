import time,pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from app.db import build_engine,Base
from app.main import app
@pytest.fixture
def setup(tmp_path,monkeypatch):
 url='sqlite:///'+str(tmp_path/'test.db');monkeypatch.setenv('DATABASE_URL',url);engine=build_engine(url);Base.metadata.create_all(engine);factory=sessionmaker(engine,expire_on_commit=False)
 import app.main as main
 import app.db as dbmod
 old_session,old_engine,old_db_session=dbmod.Session,main.engine,dbmod.Session
 main.Session=factory;main.engine=engine;dbmod.Session=factory
 with factory.begin() as db:
  from app.models import User,Developer,Product,Revision
  from app.security import hasher
  for role,email in [('moderator','moderator@example.com'),('buyer','buyer@example.com'),('developer','dev@example.com')]:
   u=User(email=email,password_hash=hasher.hash('test-password-long'),role=role,analytics_consent=False,created_at=time.time());db.add(u);db.flush()
   if role=='developer':db.add(Developer(user_id=u.id,display_name='Tester'))
  db.flush();d=db.query(Developer).first();p=Product(owner_id=d.id,slug='test-tool',status='draft',created_at=time.time(),updated_at=time.time());db.add(p);db.flush();r=Revision(product_id=p.id,version=1,data={'name':'Kube Secure','problem_solved':'Prevent unsafe AI agent actions when working with Kubernetes resources','capabilities':['policy enforcement'],'limitations':['synthetic only'],'deployment':'Local','integrations':['Kubernetes'],'pricing_model':'synthetic','documentation_url':'https://example.test/doc','evidence':[],'categories':['kubernetes','ai-security']},status='draft',created_at=time.time());db.add(r);db.flush();p.active_revision=r.id
 with TestClient(app) as c:
  tokens={}
  for role,email in [('moderator','moderator@example.com'),('buyer','buyer@example.com'),('developer','dev@example.com')]:tokens[role]=c.post('/api/auth/login',json={'email':email,'password':'test-password-long'}).json()['token']
  yield c,{k:{'Authorization':'Bearer '+v} for k,v in tokens.items()},factory
 main.Session,main.engine=old_session,old_engine;dbmod.Session=old_db_session;engine.dispose()

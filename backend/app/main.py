import os,time,re
from fastapi import FastAPI,HTTPException,Depends,Query
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select,func
from sqlalchemy.exc import SQLAlchemyError
from .db import Session,Base,engine
from .models import *
from .schemas import *
from .security import hasher,verify,digest,new_token
from .search import rank
app=FastAPI(title='Product Discovery API',version='0.1.0',docs_url='/docs')
security=HTTPBearer(auto_error=False)
@app.on_event('startup')
def schema():Base.metadata.create_all(engine)
@app.exception_handler(RequestValidationError)
async def invalid(request,exc):return JSONResponse(status_code=422,content={'detail':[{'loc':e['loc'],'msg':e['msg'],'type':e['type']} for e in exc.errors()]})
@app.exception_handler(SQLAlchemyError)
async def failed(request,exc):return JSONResponse(503,{'detail':'Storage unavailable'})
def current(auth:HTTPAuthorizationCredentials|None=Depends(security)):
 if not auth:raise HTTPException(401,'Authentication required')
 with Session() as db:
  s=db.get(SessionToken,digest(auth.credentials))
  if not s or s.expires_at<time.time():raise HTTPException(401,'Session expired')
  u=db.get(User,s.user_id)
  if not u:raise HTTPException(401,'User unavailable')
  return {'id':u.id,'role':u.role,'consent':u.analytics_consent,'email':u.email}
def optional_user(auth:HTTPAuthorizationCredentials|None=Depends(security)):
 if not auth:return None
 try:return current(auth)
 except HTTPException:return None
def allow(*roles):
 def check(u=Depends(current)):
  if u['role'] not in roles:raise HTTPException(403,'Role not permitted')
  return u
 return check
def public_product(db,p):
 r=db.get(Revision,p.active_revision) if p.active_revision else None
 if not r:return None
 allowed=('name','problem_solved','capabilities','limitations','deployment','integrations','pricing_model','documentation_url','evidence','categories')
 data={k:r.data[k] for k in allowed if k in r.data}
 return {'product_id':p.id,'slug':p.slug,'status':p.status,'updated_at':p.updated_at,'data':data,'revision':r.version,'evidence_reviewed':all(e.reviewed for e in db.scalars(select(Evidence).where(Evidence.revision_id==r.id)))}
@app.get('/api/health')
def health():return {'status':'ok','search':'lexical','mcp':'local stdio adapter'}
@app.post('/api/auth/register',status_code=201)
def register(body:Register):
 with Session.begin() as db:
  if db.scalar(select(User).where(User.email==str(body.email))):raise HTTPException(409,'Email already registered')
  u=User(email=str(body.email),password_hash=hasher.hash(body.password),role='developer',created_at=time.time());db.add(u);db.flush();dev=Developer(user_id=u.id,display_name=body.display_name);db.add(dev);db.flush();token=new_token();db.add(SessionToken(digest=digest(token),user_id=u.id,expires_at=time.time()+3600));return {'token':token,'role':u.role,'developer_id':dev.id}
@app.post('/api/auth/login')
def login(body:Login):
 with Session.begin() as db:
  u=db.scalar(select(User).where(User.email==str(body.email)))
  if not u or not verify(u.password_hash,body.password):raise HTTPException(401,'Invalid email or password')
  t=new_token();db.add(SessionToken(digest=digest(t),user_id=u.id,expires_at=time.time()+3600));return {'token':t,'role':u.role,'email':u.email,'analytics_consent':u.analytics_consent}
@app.get('/api/auth/me')
def me(u=Depends(current)):return u
@app.put('/api/privacy/consent')
def consent(body:Consent,u=Depends(current)):
 with Session.begin() as db:db.get(User,u['id']).analytics_consent=body.analytics_consent
 return {'analytics_consent':body.analytics_consent}
@app.post('/api/products',status_code=201)
def create_product(body:ProductDraft,u=Depends(allow('developer'))):
 with Session.begin() as db:
  dev=db.scalar(select(Developer).where(Developer.user_id==u['id']))
  if db.scalar(select(Product).where(Product.slug==body.slug)):raise HTTPException(409,'Slug already used')
  now=time.time();p=Product(owner_id=dev.id,slug=body.slug,status='draft',created_at=now,updated_at=now);db.add(p);db.flush();r=Revision(product_id=p.id,version=1,data=body.data.model_dump(mode='json'),status='draft',created_at=now);db.add(r);db.flush();p.active_revision=r.id
  for e in body.data.evidence:db.add(Evidence(revision_id=r.id,label=e['label'],url=e['url'],kind=e['kind'],reviewed=False))
  return {'product_id':p.id,'revision':1,'status':'draft'}
@app.post('/api/products/{pid}/submit')
def submit(pid:int,u=Depends(allow('developer'))):
 with Session.begin() as db:
  p=db.get(Product,pid);dev=db.scalar(select(Developer).where(Developer.user_id==u['id']))
  if not p or p.owner_id!=dev.id:raise HTTPException(404,'Product not found')
  r=db.get(Revision,p.active_revision);r.status='pending';r.submitted_at=time.time();p.status='pending';return {'status':'pending','revision':r.version}
@app.put('/api/products/{pid}')
def revise(pid:int,body:ProductData,u=Depends(allow('developer'))):
 with Session.begin() as db:
  p=db.get(Product,pid);dev=db.scalar(select(Developer).where(Developer.user_id==u['id']))
  if not p or p.owner_id!=dev.id:raise HTTPException(404,'Product not found')
  latest=db.scalar(select(Revision).where(Revision.product_id==pid).order_by(Revision.version.desc()))
  if latest.status=='pending':raise HTTPException(409,'Cannot edit while revision is under review')
  now=time.time();r=Revision(product_id=pid,version=latest.version+1,data=body.model_dump(mode='json'),status='draft',created_at=now);db.add(r);db.flush();p.active_revision=r.id;p.status='draft';p.updated_at=now
  for e in body.evidence:db.add(Evidence(revision_id=r.id,label=e['label'],url=e['url'],kind=e['kind'],reviewed=False))
  return {'revision':r.version,'status':'draft'}
@app.get('/api/products/mine')
def mine(u=Depends(allow('developer'))):
 with Session() as db:
  dev=db.scalar(select(Developer).where(Developer.user_id==u['id']));return [public_product(db,p) or {'product_id':p.id,'slug':p.slug,'status':p.status} for p in db.scalars(select(Product).where(Product.owner_id==dev.id))]
@app.get('/api/products/{pid}')
def detail(pid:int,u=Depends(current)):
 with Session() as db:
  p=db.get(Product,pid)
  if not p or p.status!='active':raise HTTPException(404,'Product not found')
  out=public_product(db,p)
  if u['consent']:db.add(AnalyticsEvent(user_id=u['id'],product_id=pid,kind='impression',created_at=time.time()));db.commit()
  return out
@app.post('/api/search')
def search(body:Search,u=Depends(optional_user)):
 with Session() as db:
  products=[public_product(db,p) for p in db.scalars(select(Product).where(Product.status=='active'))];products=[p for p in products if p]
  results=rank(body.problem,products,body.categories,body.deployment,body.integrations)[:body.limit]
  if u and u['consent']:
   category=body.categories[0] if body.categories else None;db.add(AnalyticsEvent(user_id=u['id'],category=category,kind='search_match' if results else 'search_no_match',created_at=time.time()));db.commit()
  return {'ranking_mode':'lexical weighted field matching; no embeddings or sponsorship','matches':results,'no_match':not results,'confidence_note':'Keyword relevance is approximate, not a quality or effectiveness score.'}
@app.get('/api/products/{pid}/metrics')
def metrics(pid:int,u=Depends(allow('developer'))):
 with Session() as db:
  dev=db.scalar(select(Developer).where(Developer.user_id==u['id']));p=db.get(Product,pid)
  if not p or p.owner_id!=dev.id:raise HTTPException(404,'Product not found')
  return {'impressions':db.scalar(select(func.count()).select_from(AnalyticsEvent).where(AnalyticsEvent.product_id==pid,AnalyticsEvent.kind=='impression')),'clicks':db.scalar(select(func.count()).select_from(AnalyticsEvent).where(AnalyticsEvent.product_id==pid,AnalyticsEvent.kind=='click')),'contact_requests':db.scalar(select(func.count()).select_from(ContactRequest).where(ContactRequest.product_id==pid))}
@app.get('/api/moderation/queue')
def queue(u=Depends(allow('moderator'))):
 with Session() as db:
  return [{'product_id':p.id,'slug':p.slug,'revision':public_product(db,p) if p.active_revision else None} for p in db.scalars(select(Product).where(Product.status=='pending'))]
@app.post('/api/moderation/{pid}')
def moderate(pid:int,body:Moderate,u=Depends(allow('moderator'))):
 with Session.begin() as db:
  p=db.get(Product,pid)
  if not p or p.status!='pending':raise HTTPException(404,'Pending product not found')
  r=db.get(Revision,p.active_revision);r.status='approved' if body.decision=='approve' else 'rejected';p.status='active' if body.decision=='approve' else 'draft';p.updated_at=time.time()
  if body.decision=='approve':
   for e in db.scalars(select(Evidence).where(Evidence.revision_id==r.id)):e.reviewed=True
  db.add(Moderation(revision_id=r.id,moderator_id=u['id'],decision=body.decision,reason=body.reason,created_at=time.time()));return {'status':p.status,'revision':r.version}
@app.post('/api/moderation/{pid}/suspend')
def suspend(pid:int,u=Depends(allow('moderator'))):
 with Session.begin() as db:
  p=db.get(Product,pid)
  if not p:raise HTTPException(404,'Product not found')
  p.status='suspended';p.updated_at=time.time();return {'status':'suspended'}
@app.post('/api/shortlists/{pid}')
def shortlist(pid:int,u=Depends(current)):
 with Session.begin() as db:
  p=db.get(Product,pid)
  if not p or p.status!='active':raise HTTPException(404,'Product not found')
  if not db.scalar(select(Shortlist).where(Shortlist.user_id==u['id'],Shortlist.product_id==pid)):db.add(Shortlist(user_id=u['id'],product_id=pid,created_at=time.time()))
  return {'saved':True}
@app.get('/api/shortlists')
def shortlists(u=Depends(current)):
 with Session() as db:
  rows=db.scalars(select(Shortlist).where(Shortlist.user_id==u['id']));return [public_product(db,db.get(Product,x.product_id)) for x in rows if db.get(Product,x.product_id).status=='active']
@app.post('/api/contact/{pid}',status_code=201)
def contact(pid:int,body:Contact,u=Depends(current)):
 if not body.consent:raise HTTPException(400,'Explicit contact consent is required')
 with Session.begin() as db:
  p=db.get(Product,pid)
  if not p or p.status!='active':raise HTTPException(404,'Product not found')
  c=ContactRequest(buyer_id=u['id'],product_id=pid,message=body.message,consent=True,created_at=time.time());db.add(c);db.flush();return {'id':c.id,'status':'local_only','notice':'Stored locally; no email or external contact was sent'}
@app.post('/api/analytics/events',status_code=202)
def analytics(body:Event,u=Depends(current)):
 if not u['consent']:raise HTTPException(403,'Opt in to analytics first')
 with Session.begin() as db:
  p=db.get(Product,body.product_id)
  if not p or p.status!='active':raise HTTPException(404,'Product not found')
  db.add(AnalyticsEvent(user_id=u['id'],product_id=p.id,kind=body.kind,created_at=time.time()))
 return {'accepted':True}
@app.get('/api/analytics/demand')
def demand(u=Depends(allow('developer','moderator'))):
 with Session() as db:
  q=select(AnalyticsEvent.category,func.count(func.distinct(AnalyticsEvent.user_id)),func.count()).where(AnalyticsEvent.user_id.is_not(None),AnalyticsEvent.category.is_not(None)).group_by(AnalyticsEvent.category)
  if u['role']=='developer':
   dev=db.scalar(select(Developer).where(Developer.user_id==u['id']));owned=select(Product.id).where(Product.owner_id==dev.id);q=q.where(AnalyticsEvent.product_id.in_(owned))
  return [{'category':cat,'accounts':n,'events':cnt} for cat,n,cnt in db.execute(q) if n>=10]

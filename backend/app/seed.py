import time
from sqlalchemy import select
from .db import Session,Base,engine
from .models import User,Developer,Product,Revision,Evidence
from .security import hasher
Base.metadata.create_all(engine)
NAMES=['Cluster Sentry','Policy Loom','Trace Harbor','Vector Foundry','Model Switchyard','Secret Orchard','Deploy Compass','Prompt Ledger','Queue Lantern','Runtime Atlas','Cloud Rook','Drift Garden','Token Boundary','Build Beacon','Mesh Notebook','Inference Relay','Audit Lantern','Cost Orchard','Schema Guard','Release Harbor']
CATS=['kubernetes','ai-security','observability','model-infrastructure','devops']
def seed():
 with Session.begin() as db:
  for role,email in [('moderator','moderator@demo.example.com'),('buyer','buyer@demo.example.com'),('developer','builder@demo.example.com')]:
   if not db.scalar(select(User).where(User.email==email)):
    u=User(email=email,password_hash=hasher.hash('synthetic-demo-'+role+'-password'),role=role,analytics_consent=False,created_at=time.time());db.add(u);db.flush()
    if role=='developer':db.add(Developer(user_id=u.id,display_name='Synthetic Demo Builder'))
  db.flush()
  if db.scalar(select(Product.id).limit(1)) is None:
   dev=db.scalar(select(Developer).where(Developer.display_name=='Synthetic Demo Builder'));now=time.time()
   for i,name in enumerate(NAMES):
    p=Product(owner_id=dev.id,slug='demo-'+str(i+1),status='active',created_at=now,updated_at=now);db.add(p);db.flush()
    data={'name':name,'problem_solved':f'{name} is a fictional example for teams working with {CATS[i%5]} workflows. It demonstrates discovery metadata only and makes no efficacy claims.','capabilities':[CATS[i%5]+' inventory','policy review','synthetic workflow'],'limitations':['Fictional listing; not available software','No independent testing or production integration'],'deployment':['Local','Self-hosted','Cloud'][i%3],'integrations':[CATS[i%5],'REST API'],'pricing_model':'Synthetic example; no price quoted','documentation_url':'https://example.test/products/'+p.slug,'evidence':[{'label':'Synthetic feature sheet','url':'https://example.test/evidence/'+p.slug,'kind':'synthetic'}],'categories':[CATS[i%5]]}
    r=Revision(product_id=p.id,version=1,data=data,status='approved',created_at=now);db.add(r);db.flush();p.active_revision=r.id;db.add(Evidence(revision_id=r.id,label='Synthetic feature sheet',url='https://example.test/evidence/'+p.slug,kind='synthetic',reviewed=True))
   p=Product(owner_id=dev.id,slug='ai-runtime-firewall-prototype',status='active',created_at=now,updated_at=now);db.add(p);db.flush()
   data={'name':'AI Runtime Firewall prototype','problem_solved':'A mock-only prototype demonstrating structured policy decisions and approvals for synthetic AI agent actions.','capabilities':['Default-deny policy evaluation','Approval workflow demonstration','Synthetic audit events'],'limitations':['Mock execution only','No Codex, Claude or Gemini integration','No Kubernetes or AWS protection','No production enforcement'],'deployment':'Local synthetic prototype','integrations':['REST API (local prototype)'],'pricing_model':'Free synthetic example','documentation_url':'https://example.test/products/ai-runtime-firewall-prototype','evidence':[{'label':'Local prototype documentation','url':'https://example.test/evidence/ai-runtime-firewall','kind':'project-documentation'}],'categories':['ai-security','kubernetes']}
   r=Revision(product_id=p.id,version=1,data=data,status='approved',created_at=now);db.add(r);db.flush();p.active_revision=r.id;db.add(Evidence(revision_id=r.id,label='Local prototype documentation',url='https://example.test/evidence/ai-runtime-firewall',kind='project-documentation',reviewed=True))
 print('Seeded 20 fictional profiles and one labeled mock-only AI Runtime Firewall prototype.')
if __name__=='__main__':seed()

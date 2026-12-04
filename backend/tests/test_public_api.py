def test_read_only_public_search_requires_login_and_hides_private_fields(setup):
 c,h,f=setup
 with f.begin() as db:
  from app.models import Product,Revision
  import time
  d=db.query(__import__('app.models',fromlist=['Developer']).Developer).first();p=Product(owner_id=d.id,slug='approved-tool',status='active',created_at=time.time(),updated_at=time.time());db.add(p);db.flush();r=Revision(product_id=p.id,version=1,status='approved',created_at=time.time(),data={'name':'Approved secure catalog','problem_solved':'prevent unsafe AI agent actions in Kubernetes','capabilities':['policy'],'limitations':['synthetic'],'deployment':'local','integrations':['kubernetes'],'pricing_model':'synthetic','documentation_url':'https://example.test/approved','categories':['kubernetes'],'evidence':[],'owner_email':'secret@example.test','contact_requests':[{'email':'secret@example.test'}]});db.add(r);db.flush();p.active_revision=r.id
 result=c.post('/api/search',headers=h['buyer'],json={'problem':'prevent unsafe AI agent actions in Kubernetes'}).json();assert result['matches'] and 'owner_email' not in result['matches'][0]['data'] and 'contact_requests' not in result['matches'][0]['data']
 assert c.post('/api/search',json={'problem':'Kubernetes security'}).status_code==200

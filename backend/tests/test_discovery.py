import pytest
from app.models import Product,AnalyticsEvent,ContactRequest

def auth(c,headers,path,method='get',**kw):return getattr(c,method)(path,headers=headers,**kw)
def test_draft_private_publish_and_suspend(setup):
 c,h,f=setup
 assert c.get('/api/search',headers=h['buyer']).status_code in (404,405)
 assert c.post('/api/search',headers=h['buyer'],json={'problem':'prevent unsafe AI agent actions in Kubernetes'}).json()['matches']==[]
 assert c.get('/api/products/mine',headers=h['buyer']).status_code==403
 p=None
 with f() as db:pid=db.query(Product).first().id
 assert c.get(f'/api/products/{pid}',headers=h['buyer']).status_code==404
 assert c.get('/api/moderation/queue',headers=h['developer']).status_code==403
 assert c.post(f'/api/products/{pid}/submit',headers=h['developer']).status_code==200
 assert len(c.get('/api/moderation/queue',headers=h['moderator']).json())==1
 assert c.post(f'/api/moderation/{pid}',headers=h['moderator'],json={'decision':'approve','reason':'Synthetic test approval'}).json()['status']=='active'
 r=c.post('/api/search',headers=h['buyer'],json={'problem':'prevent unsafe AI agent actions in Kubernetes'}).json()
 assert r['matches'] and r['ranking_mode'].startswith('lexical')
 assert c.post(f'/api/moderation/{pid}/suspend',headers=h['moderator']).json()['status']=='suspended'
 assert c.post('/api/search',headers=h['buyer'],json={'problem':'prevent unsafe AI agent actions in Kubernetes'}).json()['matches']==[]
def test_owner_contact_shortlist_and_metrics(setup):
 c,h,f=setup
 with f() as db:pid=db.query(Product).first().id
 c.post(f'/api/products/{pid}/submit',headers=h['developer']);c.post(f'/api/moderation/{pid}',headers=h['moderator'],json={'decision':'approve','reason':'Evidence synthetic approved'})
 assert c.put(f'/api/products/{pid}',headers=h['buyer'],json={}).status_code==403
 assert c.post(f'/api/shortlists/{pid}',headers=h['buyer']).status_code==200
 assert len(c.get('/api/shortlists',headers=h['buyer']).json())==1
 assert c.post(f'/api/contact/{pid}',headers=h['buyer'],json={'message':'Can you share more details?','consent':False}).status_code==400
 r=c.post(f'/api/contact/{pid}',headers=h['buyer'],json={'message':'Can you share more details?','consent':True})
 assert r.json()['status']=='local_only' and 'no email' in r.json()['notice']
 assert c.get(f'/api/products/{pid}/metrics',headers=h['developer']).json()['contact_requests']==1
 assert c.get(f'/api/products/{pid}/metrics',headers=h['buyer']).status_code==403
def test_evidence_urls_and_untrusted_description(setup):
 c,h,_=setup
 from app.schemas import ProductData
 import pytest
 from pydantic import ValidationError
 base={'name':'Tool','problem_solved':'Long enough problem description for validating the schema','capabilities':['A'],'limitations':['B'],'deployment':'Local','integrations':[],'pricing_model':'free','documentation_url':'https://example.test/doc','categories':['devops']}
 with pytest.raises(ValidationError):ProductData.model_validate({**base,'evidence':[{'label':'x','url':'http://127.0.0.1/admin','kind':'doc'}]})
 with pytest.raises(ValidationError):ProductData.model_validate({**base,'evidence':[{'label':'x','url':'https://example.test/doc','kind':'doc','secret':'bad'}]})
@pytest.mark.parametrize('problem,want', [('prevent unsafe AI agent actions in Kubernetes','kubernetes'),('solve quantum knitting for dolphins','none')])
def test_search_ranking_fixture(setup,problem,want):
 from app.search import rank
 products=[{'product_id':1,'slug':'x','data':{'name':'Kubernetes AI guard','problem_solved':'prevent unsafe AI agent actions in Kubernetes','capabilities':['policy enforcement'],'categories':['kubernetes'],'integrations':[],'deployment':'Local'}}]
 matches=rank(problem,products)
 assert (bool(matches))==(want!='none')

"""Evaluate lexical ranking over twenty explicit synthetic query/expected-slug labels."""
import json,os,sys,time,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.search import rank
from app.seed import NAMES,CATS
products=[]
for i,name in enumerate(NAMES):
 slug='demo-'+str(i+1);cat=CATS[i%5];products.append({'product_id':i+1,'slug':slug,'data':{'name':name,'problem_solved':f'{name} is a fictional example for teams working with {cat} workflows. It demonstrates discovery metadata only and makes no efficacy claims.','capabilities':[cat+' inventory','policy review','synthetic workflow'],'categories':[cat],'integrations':[cat,'REST API'],'deployment':['Local','Self-hosted','Cloud'][i%3]}})
queries=[]
for i in range(20):
 cat=CATS[i%5];product=products[i];queries.append({'query':f'help with {cat} inventory workflow {NAMES[i].split()[0].lower()}','expected_slug':product['slug']})
queries += [{'query':'quantum knitting for dolphins','expected_slug':None},{'query':'interplanetary banana orchestration','expected_slug':None}]
lat=[];hits=0;rows=[]
for x in queries:
 t=time.perf_counter();res=rank(x['query'],products);lat.append((time.perf_counter()-t)*1000);top=[p['slug'] for p in res[:5]];hit=x['expected_slug'] in top if x['expected_slug'] else not top;hits+=int(hit);rows.append({**x,'top5':top,'hit_at_5':hit,'returned':len(res)})
report={'conditions':{'profiles':20,'queries':len(queries),'labeled_relevant_queries':20,'labeled_no_match_queries':2,'machine':'local dev host','mode':'single-threaded in-process function, in-memory synthetic profiles','warmup':0},'precision_at_5':round(hits/len(queries),4),'relevant_query_recall_at_5':round(sum(r['hit_at_5'] for r in rows[:20])/20,4),'no_match_correct':all(not r['top5'] for r in rows[-2:]),'latency_ms':{'median':round(statistics.median(lat),4),'p95':round(sorted(lat)[int(len(lat)*.95)-1],4),'max':round(max(lat),4)},'queries':rows,'limitations':'Expected labels are authored synthetic associations, not user intent judgments. Search returns lexical matches without a score threshold; precision@5 uses whether the expected synthetic slug appears in top five. No product quality or demand conclusions.'}
Path('docs/search-evaluation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('queries',)},indent=2))

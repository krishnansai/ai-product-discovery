import re
SYNONYMS={'prevent':['block','stop','deny','guard'],'unsafe':['risky','dangerous','harmful'],'ai':['agent','llm','model'],'agent':['ai','assistant'],'kubernetes':['k8s','cluster'],'k8s':['kubernetes','cluster'],'actions':['tools','operations','calls'],'security':['secure','protection','safety'],'infrastructure':['cloud','platform','systems']}
STOP={'the','a','an','to','in','of','for','and','with','on','our','my','is','are','can','that','from','how','do','i'}
def terms(text):
 out=set(re.findall(r'[a-z0-9]+',text.lower()))-STOP
 for word in tuple(out):out.update(SYNONYMS.get(word,[]))
 return out
def rank(problem,products,categories=(),deployment=None,integrations=()):
 q=terms(problem);result=[]
 for p in products:
  d=p['data']; fields={'name':terms(d['name']),'problem':terms(d['problem_solved']),'capabilities':terms(' '.join(d['capabilities'])),'categories':terms(' '.join(d['categories'])),'integrations':terms(' '.join(d['integrations']))}
  if categories and not set(categories).intersection(d['categories']):continue
  if deployment and deployment.lower() not in d['deployment'].lower():continue
  if integrations and not set(map(str.lower,integrations)).intersection(map(str.lower,d['integrations'])):continue
  score=sum(len(q&fields[k])*w for k,w in [('name',4),('problem',3),('capabilities',2),('categories',1),('integrations',1)])
  if score:result.append({**p,'score':score,'match_reasons':[{'field':k,'terms':sorted(q&v)} for k,v in fields.items() if q&v]})
 return sorted(result,key=lambda p:(-p['score'],p['product_id']))

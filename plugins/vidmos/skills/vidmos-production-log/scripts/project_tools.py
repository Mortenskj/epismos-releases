"""Validate the declared vidMOS project subset or export its readable log. Stdlib only."""
import argparse,json,math,sys
from pathlib import Path
MAX=2000000
def pairs(ps):
 d={}
 for k,v in ps:
  if k in d or k in {'__proto__','constructor','prototype'}:raise ValueError('Duplicate or unsafe key: '+k)
  d[k]=v
 return d
def require(c,m):
 if not c:raise ValueError(m)
def read(path):
 p=Path(path);require(p.stat().st_size<=MAX,'Maximum project size is 2 MB')
 d=json.loads(p.read_text('utf-8'),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('Non-finite number')))
 validate(d);return d
def validate(d):
 require(isinstance(d,dict) and type(d.get('schemaVersion')) is int and d.get('schemaVersion')==1,'Unsupported schemaVersion')
 for k in ['projectId','title','createdAt','updatedAt']:require(isinstance(d.get(k),str) and bool(d[k].strip()),'Missing '+k)
 require(isinstance(d.get('brief'),dict),'Missing brief')
 for k in ['idea','audience','mood','product','voice','lock']:require(isinstance(d['brief'].get(k),str),'Invalid brief '+k)
 require(d['brief'].get('format') in ['16:9','9:16','1:1','4:5'],'Invalid format')
 v=d['brief'].get('duration');require(type(v) in (int,float) and math.isfinite(v) and 1<=v<=120,'Invalid duration: 1 to 120 seconds')
 providers=['none','seedance','veo','runway','kling','luma','ltx'];require(d['brief'].get('provider') in providers,'Invalid provider: use one of '+', '.join(providers)+' (none = own footage, no AI video service)')
 sets={}
 for k,limit in [('references',100),('shots',30),('prompts',500),('takes',500),('events',1500)]:
  a=d.get(k);require(isinstance(a,list) and len(a)<=limit,'Invalid '+k)
  require(all(isinstance(x,dict) and isinstance(x.get('id'),str) and x['id'] for x in a),'Invalid ID in '+k)
  sets[k]={x['id'] for x in a};require(len(sets[k])==len(a),'Duplicate ID in '+k)
 for r in d['references']:
  require(r.get('role') in ['IDENTITY','PRODUCT','WARDROBE','LOCATION','COMPOSITION','STYLE','MOTION','PERFORMANCE','AUDIO'],'Invalid reference role')
  require(r.get('rights') in ['unknown','owned','licensed','consented'],'Invalid rights status')
  for k in ['label','notes','uri']:require(isinstance(r.get(k),str) and len(r[k])<=8000,'Invalid reference '+k)
 for s in d['shots']:
  require(type(s.get('seconds')) is int and 1<=s['seconds']<=30,'Invalid shot duration')
  require(isinstance(s.get('referenceIds'),list) and all(r in sets['references'] for r in s['referenceIds']),'Invalid reference binding')
  for k in ['title','storyJob','composition','action','camera','audio','lock','first','last']:require(isinstance(s.get(k),str),'Invalid shot '+k)
 for p in d['prompts']:
  require(p.get('shotId') in sets['shots'] and isinstance(p.get('snapshot'),dict) and isinstance(p.get('text'),str),'Invalid prompt binding/snapshot/text')
 for t in d['takes']:
  require(t.get('shotId') in sets['shots'] and t.get('promptId') in sets['prompts'],'Invalid take binding')
  require(next(p['shotId'] for p in d['prompts'] if p['id']==t['promptId'])==t['shotId'],'Cross-shot prompt binding')
  require(t.get('rating') in ['unreviewed','accepted','rejected','hold'],'Invalid review state')
  require(t.get('hardLockPassed') is None or type(t['hardLockPassed']) is bool,'Invalid hard-lock state')
  require(t['rating']!='accepted' or t.get('reviewScope')=='full','Accepted take without full media review');require(t['rating']!='accepted' or t['hardLockPassed'] is True,'Accepted take without hard-lock check')
  require(t.get('currency') in [None,'DKK','USD','EUR','CREDITS'],'Invalid currency')
  v=t.get('cost');require(v is None or type(v) in (int,float) and math.isfinite(v) and v>=0,'Invalid/unknown cost')
 if 'release' in d:
  require(isinstance(d['release'],dict),'Invalid release record')
  for k in ['rights','voice','disclosure','captions']:require(isinstance(d['release'].get(k),str),'Invalid release '+k)
  require(d['release'].get('finalReview') in ['pending','hold','ready'],'Invalid final review')
 return d
def export(d):
 out=[f"# {d['title']}",'',f"vidMOS project {d['projectId']} · {d['updatedAt']}",'',d['brief']['idea'],'',f"Format {d['brief']['format']} · {d['brief']['duration']} s · provider {d['brief']['provider']}",'','## References']
 for r in d['references']:out.append(f"- {r['id']} · {r.get('role')} · {r.get('label')} · declared rights: {r.get('rights')}")
 out.extend(['','## Shots'])
 for s in d['shots']:out.append(f"- {s['id']} · {s['title']} · {s['seconds']} s · {s['storyJob']} · references: {', '.join(s['referenceIds']) or 'none'}")
 for p in d['prompts']:out.extend(['',f"## Prompt {p['id']} · shot {p['shotId']}",'',p['text']])
 out.extend(['','## Takes'])
 for t in d['takes']:out.append(f"- {t['id']} · {t['rating']} · prompt {t['promptId']} · cost {t.get('cost') if t.get('cost') is not None else 'UNKNOWN'} {t.get('currency') or 'UNKNOWN UNIT'} · {t.get('notes','')}")
 out.extend(['','This validates a data subset, not media quality, rights clearance or provider execution.'])
 return '\n'.join(out)+'\n'
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('operation',choices=['validate','export']);a.add_argument('project');a.add_argument('output',nargs='?');x=a.parse_args()
 try:
  d=read(x.project)
  if x.operation=='export':
   require(x.output is not None,'Output path required');p=Path(x.output);require(not p.exists(),'Output exists; choose a new path');p.write_text(export(d),'utf-8')
  print(json.dumps({'data_subset':'PASS','projectId':d['projectId'],'shots':len(d['shots']),'prompts':len(d['prompts']),'takes':len(d['takes']),'media_review':'NOT_RUN'},ensure_ascii=False));return 0
 except (OSError,ValueError,TypeError,KeyError,StopIteration,RecursionError) as e:
  print(json.dumps({'data_subset':'FAIL','error':str(e)}));return 1
if __name__=='__main__':sys.exit(main())

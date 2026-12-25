import json,math,os,sys
from collections import Counter,defaultdict
ROOT=os.path.join(os.path.dirname(__file__),'..')
def wilson(k,n,z=1.96):
 if n==0: return [0,0]
 p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [max(0,c-h),min(1,c+h)]
def stratified(rows,frame_n=10000):
 # strata equal 1000 each; eligible denominator per stratum
 est=0; var=0; details=[]
 for s in range(10):
  sub=[r for r in rows if r['stratum']==s and r.get('leaf') not in ('fetch_error','no_manifest')]
  k=sum(r.get('unresolved',False) for r in sub); n=len(sub)
  p=k/n if n else 0; W=0.1; est+=W*p
  if n>1: var+=W*W*(1-n/1000)*p*(1-p)/(n-1)
  details.append({'stratum':s,'k':k,'n':n,'rate':p})
 se=math.sqrt(var)
 return est,[max(0,est-1.96*se),min(1,est+1.96*se)],details
def analyze(mode):
 rows=json.load(open(os.path.join(ROOT,'results',f'{mode}.json')))
 frame=json.load(open(os.path.join(ROOT,'data','frame.json')))
 elig=[r for r in rows if r.get('leaf') not in ('fetch_error','no_manifest')]
 k=sum(r.get('unresolved',False) for r in elig)
 est,ci,det=stratified(rows)
 authors=Counter(r['authors'] for r in elig if r.get('unresolved'))
 top=authors.most_common(1)[0] if authors else ('',0)
 excl=[r for r in elig if r['authors']!=top[0]]
 # weighted excl: recompute stratified on excl rows (strata denominators shrink)
 est_excl,ci_excl,_=stratified(excl)
 active=[r for r in elig if r['published']>='2025-01-01']
 ka=sum(r.get('unresolved',False) for r in active)
 tb=[r for r in elig if r.get('track_b') is not None]
 tbk=sum(bool(r['track_b']) for r in tb)
 summary={'mode':mode,'frame_n':len(frame),'n':len(rows),'eligible':len(elig),
  'leaf':dict(Counter(r.get('leaf') for r in rows)),
  'headline_k':k,'headline_unweighted':k/len(elig) if elig else 0,
  'headline_weighted':est,'headline_ci95_fpc':ci,'strata':det,
  'authors_headline':len(authors),'top_author':top,
  'excl_top_author_weighted':est_excl,
  'active_k':ka,'active_n':len(active),'active_rate':ka/len(active) if active else 0,
  'track_b_k':tbk,'track_b_n':len(tb),'track_b_rate':tbk/len(tb) if tb else 0,
  'track_b_unresolved_overlap':sum(bool(r['track_b']) and r.get('unresolved') for r in tb),
  'manski':[k/len(rows),(k+(len(rows)-len(elig)))/len(rows)],
  'declared_rate':sum(r.get('declared',False) for r in elig)/len(elig),
  'tag_rate':sum(r.get('tag_resolved',False) for r in elig)/len(elig),
  'floor_rate':sum(r.get('floor_resolved',False) for r in elig)/len(elig),
  'saturated_downloads':sum(r['downloads']>=2147483647 for r in frame)}
 if mode=='pilot':
  summary['gates']={'frame':len(frame)>=10000,'eligible':len(elig)>=200,
   'errors':(len(rows)-len(elig))/len(rows)<=0.05,'headline':est>=0.15,
   'authors':len(authors)>=20,'excl_top':est_excl>=0.12,'active':summary['active_rate']>=0.10}
  summary['pilot_pass']=all(summary['gates'].values())
 json.dump(summary,open(os.path.join(ROOT,'results',f'{mode}_summary.json'),'w'),indent=1)
 print(json.dumps(summary,indent=1))
 return summary
if __name__=='__main__':
 analyze(sys.argv[1] if len(sys.argv)>1 else 'pilot')

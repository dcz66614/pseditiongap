import json, os, random, re, subprocess, sys, time, urllib.parse, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..','src'))
from ps_edition_gap.core import strip_html, parse_manifest, classify, track_b
ROOT=os.path.join(os.path.dirname(__file__),'..')
def curl(url, timeout=60, direct=True):
    env=dict(os.environ)
    p=subprocess.run(['curl','-sS','--max-time',str(timeout),'-A','PsEditionGap-research',url],
                     capture_output=True, env=env)
    if p.returncode!=0: raise RuntimeError(p.stderr.decode(errors='replace')[:200])
    return p.stdout

def fetch_frame(limit=10000):
    from concurrent.futures import ThreadPoolExecutor
    def page(skip):
        top=min(100,limit-skip)
        q=(f"$filter=IsLatestVersion eq true and IsPrerelease eq false and substringof('PSModule',Tags)"
           f"&$orderby=DownloadCount desc&$top={top}&$skip={skip}"
           f"&$select=Id,Version,Authors,Tags,DownloadCount,Published")
        u='https://www.powershellgallery.com/api/v2/Packages?'+urllib.parse.quote(q,safe="=&$'(),")
        xml=curl(u,direct=False).decode(errors='replace')
        out=[]
        import html as H
        for e in re.findall(r'<entry>(.*?)</entry>',xml,re.S):
            def g(tag):
                m=re.search(r'<d:'+tag+r'[^>]*>(.*?)</d:'+tag+r'>',e,re.S)
                return m.group(1).strip() if m else ''
            out.append({'rank':skip+len(out)+1,'id':H.unescape(g('Id')),'version':g('Version'),
                'authors':H.unescape(g('Authors')),'tags':H.unescape(g('Tags')).split(),
                'downloads':int(g('DownloadCount') or 0),'published':g('Published')})
        print('page',skip,len(out),flush=True)
        return out
    with ThreadPoolExecutor(max_workers=10) as ex:
        pages=list(ex.map(page,range(0,limit,100)))
    return [r for pg in pages for r in pg]

def fetch_content(mid,version,filename):
    u=(f"https://www.powershellgallery.com/packages/{urllib.parse.quote(mid)}/"
       f"{urllib.parse.quote(version)}/Content/{urllib.parse.quote(filename)}")
    raw=curl(u).decode(errors='replace')
    if 'request entity is too large' in raw.lower(): raise RuntimeError('413')
    text=strip_html(raw)
    # content starts after title line containing filename
    return text

def process(row):
    rec=dict(row)
    try:
        text=fetch_content(row['id'],row['version'],row['id']+'.psd1')
        if 'Module manifest' not in text and '@{' not in text:
            rec.update(leaf='no_manifest',error='no manifest text'); return rec
        parsed=parse_manifest(text)
        rec.update(parsed); rec.update(classify(parsed,row['tags']))
        rec['manifest_excerpt']='\n'.join(l.strip() for l in text.splitlines()
            if re.search(r'CompatiblePSEditions|PowerShellVersion|RootModule|ModuleVersion',l))[:1500]
        # Track B root psm1
        rec['track_b']=None
        root=parsed.get('root_module') or ''
        if root.lower().endswith('.psm1') and '/' not in root and '\\' not in root:
            try:
                t2=fetch_content(row['id'],row['version'],root)
                rec['track_b']=track_b(t2)
            except Exception as e:
                rec['track_b_error']=str(e)[:120]
    except Exception as e:
        rec.update(leaf='fetch_error',error=str(e)[:200])
    return rec

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'pilot'
    frame_path=os.path.join(ROOT,'data','frame.json')
    if os.path.exists(frame_path):
        frame=json.load(open(frame_path))
    else:
        frame=fetch_frame()
        json.dump(frame,open(frame_path,'w'),indent=1)
    print('frame rows',len(frame),'sha',hashlib.sha256(open(frame_path,'rb').read()).hexdigest())
    n_per=24 if mode=='pilot' else 120
    seed=10581
    rng=random.Random(seed)
    strata=[frame[i*1000:(i+1)*1000] for i in range(10)]
    sample=[]
    for i,s in enumerate(strata):
        for r in rng.sample(s,min(n_per,len(s))):
            sample.append({**r,'stratum':i})
    out=os.path.join(ROOT,'results',f'{mode}.json')
    done={}
    if os.path.exists(out):
        done={r['id']:r for r in json.load(open(out))}
    from concurrent.futures import ThreadPoolExecutor, as_completed
    todo=[r for r in sample if not (r['id'] in done and done[r['id']].get('leaf')!='fetch_error')]
    results=[done[r['id']] for r in sample if r['id'] in done and done[r['id']].get('leaf')!='fetch_error']
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs={ex.submit(process,r):r for r in todo}
        for i,f in enumerate(as_completed(futs)):
            rec=f.result(); results.append(rec)
            print(i+1,len(todo),rec['id'],rec.get('leaf'),flush=True)
            json.dump(results,open(out,'w'),indent=1)
    order={r['id']:i for i,r in enumerate(sample)}
    results.sort(key=lambda r:order[r['id']])
    json.dump(results,open(out,'w'),indent=1)
    print('done',len(results))

import argparse, json, os, subprocess, sys, urllib.parse
from .core import strip_html, parse_manifest, classify

def main(argv=None):
    ap=argparse.ArgumentParser(prog='ps-edition-gap')
    ap.add_argument('module',nargs='?')
    ap.add_argument('--version')
    ap.add_argument('--manifest')
    ap.add_argument('--tags',default='')
    a=ap.parse_args(argv)
    try:
        if a.manifest:
            text=open(a.manifest,errors='replace').read(); tags=a.tags.split()
        elif a.module:
            # resolve version via OData if needed
            version=a.version
            tags=a.tags.split()
            if not version:
                q=f"$filter=Id eq '{a.module}' and IsLatestVersion eq true&$select=Id,Version,Tags"
                u='https://www.powershellgallery.com/api/v2/Packages?'+urllib.parse.quote(q,safe="=&$'(),")
                xml=subprocess.run(['curl','-sS','--max-time','60',u],capture_output=True,text=True).stdout
                import re,html
                m=re.search(r'<d:Version>(.*?)</d:Version>',xml); t=re.search(r'<d:Tags>(.*?)</d:Tags>',xml)
                if not m: raise RuntimeError('module not found')
                version=m.group(1); tags=html.unescape(t.group(1)).split() if t else []
            u=(f"https://www.powershellgallery.com/packages/{urllib.parse.quote(a.module)}/"
               f"{urllib.parse.quote(version)}/Content/{urllib.parse.quote(a.module+'.psd1')}")
            env=dict(os.environ)
            p=subprocess.run(['curl','-sS','--max-time','60',u],capture_output=True,env=env)
            if p.returncode!=0: raise RuntimeError('fetch failed')
            text=strip_html(p.stdout.decode(errors='replace'))
        else:
            ap.print_usage(); return 2
        parsed=parse_manifest(text); cls=classify(parsed,tags)
        print(json.dumps({'module':a.module,'parsed':parsed,'classification':cls},indent=1))
        return 1 if cls['unresolved'] else 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__=='__main__':
    sys.exit(main())

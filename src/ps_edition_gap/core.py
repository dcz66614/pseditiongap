import html, re

REMOVED = ["Get-WmiObject","Invoke-WmiMethod","Set-WmiInstance","Remove-WmiObject","Register-WmiEvent",
"Get-EventLog","Write-EventLog","New-EventLog","Clear-EventLog","Remove-EventLog","Limit-EventLog","Show-EventLog",
"Add-PSSnapin","Get-PSSnapin","Remove-PSSnapin","ConvertFrom-String","New-WebServiceProxy"]

def strip_html(s):
    s = re.sub(r'(?is)<(script|style).*?</\1>', ' ', s)
    s = re.sub(r'(?i)<br\s*/?>', '\n', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    return html.unescape(s)

def strip_comments(text):
    # Remove <# #> blocks and # line comments outside single/double quotes (approx, line-wise)
    text = re.sub(r'(?s)<#.*?#>', ' ', text)
    out=[]
    for line in text.splitlines():
        in_s=in_d=False; cut=len(line)
        for i,ch in enumerate(line):
            if ch=="'" and not in_d: in_s=not in_s
            elif ch=='"' and not in_s: in_d=not in_d
            elif ch=='#' and not in_s and not in_d: cut=i; break
        out.append(line[:cut])
    return "\n".join(out)

def _values_after(text, key):
    m = re.search(r'(?im)(?:^|[;{])\s*'+key+r'\s*=\s*([^\n;]+)', text)
    if not m: return None
    rest = m.group(1)
    # join continuation lines if @(... unclosed
    if rest.count('@(') and rest.count(')')==0:
        tail = text[m.end():m.end()+2000]
        rest += tail.split(')')[0]+')'
    return rest

def parse_manifest(text):
    clean = strip_comments(text)
    if '@{' not in clean and 'ModuleVersion' not in clean:
        raise ValueError('no manifest hashtable')
    compat_raw = _values_after(clean, 'CompatiblePSEditions')
    compat=[]
    if compat_raw:
        compat=[v for v in re.findall(r"'(Desktop|Core)'|\"(Desktop|Core)\"|\b(Desktop|Core)\b", compat_raw) for v in v if v]
        compat=sorted(set(compat))
    psv_raw=_values_after(clean,'PowerShellVersion')
    psv=None
    if psv_raw:
        m=re.search(r"(\d+(?:\.\d+){0,3})",psv_raw)
        if m: psv=m.group(1)
    root_raw=_values_after(clean,'RootModule')
    root=None
    if root_raw:
        m=re.search(r"'([^']+)'|\"([^\"]+)\"",root_raw)
        if m: root=m.group(1) or m.group(2)
    return {'compatible':compat,'powershell_version':psv,'root_module':root,
            'compat_raw':(compat_raw or '').strip()[:200],'psv_raw':(psv_raw or '').strip()[:200]}

def version_ge(v, floor=(6,0)):
    if not v: return False
    parts=tuple(int(x) for x in v.split('.'))
    return parts+(0,)*(len(floor)-len(parts)) >= floor

def classify(parsed, tags):
    tagset={t.lower() for t in tags}
    declared=bool(parsed['compatible'])
    tag_resolved=bool(tagset & {'psedition_desktop','psedition_core'})
    floor=version_ge(parsed['powershell_version'])
    unresolved=not (declared or tag_resolved or floor)
    if unresolved: leaf='unresolved'
    elif declared: leaf='declared'
    elif tag_resolved: leaf='tag_only'
    else: leaf='floor_only'
    return {'declared':declared,'tag_resolved':tag_resolved,'floor_resolved':floor,
            'unresolved':unresolved,'leaf':leaf}

def track_b(text):
    hits=[]
    for line in text.splitlines():
        s=line.strip()
        if not s or s.startswith('#'): continue
        if re.search(r'PSEdition|Desktop|Core',s) and re.search(r'if|eq|ne|switch',s,re.I): continue
        for cmd in REMOVED:
            if re.search(r'(?i)(?<![\w-])'+re.escape(cmd)+r'(?![\w-])',s):
                hits.append({'cmdlet':cmd,'line':s[:240]})
    return hits

#!/usr/bin/env python3
"""statusMOS R1 offline static HTML preflight. No network, no JavaScript execution, no writes."""
from __future__ import annotations
import argparse, hashlib, json, pathlib, re, sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

class Probe(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags=[];self.ids=set();self.links=[];self.assets=[];self.flags={"lang":False,"title":False,"viewport":False,"main":False}
        self.image_issues=[];self.script_issues=[];self.title_depth=0;self.title_text=[]
    def handle_starttag(self,tag, attrs):
        a=dict(attrs);line=self.getpos()[0];self.tags.append((tag,line))
        if a.get('id'):self.ids.add(a['id'])
        if tag=='html' and (a.get('lang') or '').strip():self.flags['lang']=True
        if tag=='title':self.title_depth+=1
        if tag=='main':self.flags['main']=True
        if tag=='meta' and (a.get('name') or '').lower()=='viewport' and a.get('content'):self.flags['viewport']=True
        if tag=='a' and a.get('href') is not None:
            self.links.append((a['href'],line))
            if a.get('target')=='_blank' and not {'noopener','noreferrer'}.intersection((a.get('rel') or '').split()):self.script_issues.append(('external_new_tab_missing_rel',line))
        if tag in ('img','script','link','source'):
            for attr in ('src','href'):
                if a.get(attr):self.assets.append((a[attr],line))
        if tag=='img' and a.get('alt') is None:self.image_issues.append(line)
    def handle_endtag(self,tag):
        if tag=='title' and self.title_depth:self.title_depth-=1
    def handle_data(self,data):
        if self.title_depth:self.title_text.append(data)
    def finish(self):self.flags['title']=bool(' '.join(self.title_text).strip())

def check(p: pathlib.Path):
    raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    pr=Probe();pr.feed(raw.decode('utf-8','replace'));pr.close();pr.finish()
    issues=[]
    for name,passed in pr.flags.items():
        if not passed:issues.append({'rule':f'missing_{name}','level':'WARN','line':None})
    for line in pr.image_issues:issues.append({'rule':'missing_image_alt','level':'WARN','line':line})
    for rule,line in pr.script_issues:issues.append({'rule':rule,'level':'WARN','line':line})
    def local(ref):
        if ref.startswith(('data:','mailto:','tel:','javascript:','blob:','#')):return None
        u=urlsplit(ref)
        if u.scheme or u.netloc or ref.startswith('//'):return None
        path=unquote(u.path)
        if not path:return None
        return pathlib.Path(path) if not path.startswith('/') else None  # absolute needs deployment root
    for ref,line in pr.assets:
        item=local(ref)
        if item and not (p.parent/item).exists():issues.append({'rule':'missing_local_asset','level':'FAIL','line':line,'ref':ref})
    for ref,line in pr.links:
        u=urlsplit(ref)
        if u.scheme or u.netloc or u.path or not u.fragment or u.fragment.startswith(('/', '!/')):
            continue
        if u.fragment not in pr.ids and unquote(u.fragment) not in pr.ids:
            issues.append({'rule':'unresolved_local_anchor','level':'WARN','line':line,'ref':ref})
    return {'file':str(p.resolve()),'sha256':digest,'assessment':'STATIC_FILE_CHECK_ONLY','results':issues,'checks_passed':len(issues)==0,'not_run':['JavaScript runtime','deployed HTTP headers','authentication','authorization','TLS/DNS','backend','restore drill','production vulnerability assessment']}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('html');ap.add_argument('--json',action='store_true');ns=ap.parse_args()
    p=pathlib.Path(ns.html)
    if not p.is_file() or p.suffix.lower() not in ('.html','.htm'):
        ap.error('Provide an existing local .html or .htm file')
    if p.stat().st_size>16*1024*1024:ap.error('file too large for bounded static preflight')
    out=check(p)
    print(json.dumps(out,indent=2))
    return 0 if out['checks_passed'] else 2
if __name__=='__main__':sys.exit(main())

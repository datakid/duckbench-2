import sys,os,re,mimetypes
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));H=R+'/tests/';D=H+'node_modules/@duckdb/duckdb-wasm/dist/'
errs=[]
def serve(route):
    u=route.request.url.split('?')[0]
    if 'jsdelivr' in u:
        p=H+'aq.js' if 'arquero' in u else H+'duck.js' if u.endswith('+esm') else D+u.split('/dist/')[-1]
    elif u.startswith('http://localhost/'): p=os.path.join(R,u[17:] or 'index.html')
    elif u.startswith('https://extensions.duckdb.org/'): return route.continue_()
    else: return route.abort()
    if not os.path.isfile(p): return route.fulfill(status=404)
    if p.endswith('index.html'):
        s=open(p).read(); i=s.rindex('</script>')
        return route.fulfill(body=s[:i]+'window.__ev=c=>eval(c);\n'+s[i:],content_type='text/html')
    t={'js':'text/javascript','mjs':'text/javascript','wasm':'application/wasm','html':'text/html','css':'text/css'}.get(p.rsplit('.',1)[-1],'application/octet-stream')
    route.fulfill(body=open(p,'rb').read(),content_type=t,headers={'access-control-allow-origin':'*'})
def boot(p,w=1280,h=800,scheme='dark'):
    b=p.chromium.launch(); c=b.new_context(viewport={'width':w,'height':h},color_scheme=scheme); c.route('**/*',serve); pg=c.new_page()
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type in('error','warning') or 'selftest' in m.text.lower() or 'FAIL' in m.text else None)
    return b,pg

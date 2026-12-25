from run import *
old=serve
def serve2(route):
    if route.request.url=='http://localhost/index.html':
        s=open(R+'/index.html').read(); i=s.rindex('</script>')
        return route.fulfill(body=s[:i]+'window.__ev=c=>eval(c);\n'+s[i:],content_type='text/html')
    old(route)
import run; run.serve=serve2
JS='''(async()=>{const d=createEngine("duckdb");await d.init();
const sql="SELECT * FROM (VALUES (10::BIGINT,10::DECIMAL(18,4)),(9,9),(100,100)) t(n,m)",out=[];
for(const column of ["n","m"]){const r=await runPage(sql,0,10,{column,direction:"asc",nullsLast:true},"natural");out.push(r.rows.map(x=>Number(x[0])).join())}
return out})()'''
with sync_playwright() as p:
    b,pg=boot(p); pg.goto('http://localhost/index.html'); pg.wait_for_function('!!window.__ev')
    out=pg.evaluate('s=>window.__ev(s)',JS); b.close()
ok=out==['9,10,100']*2
print('preview sort',out,'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)

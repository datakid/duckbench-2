from run import *
import json
results=[]
def check(name,ok,info=''):
    results.append(ok); print('PASS' if ok else 'FAIL',name,info)
def rows(pg): return pg.inner_text('#sbRows').split()[0]
def until(pg,n):
    try: pg.wait_for_function(f"document.querySelector('#sbRows').textContent.trim().split(' ')[0]==='{n}'",timeout=60000); return True
    except Exception: return False
STEP="commitInstantStep('filter',{column:'quantity',mode:'operator',operator:'>',value:'1'})"
with sync_playwright() as p:
    for eng in ['duckdb','arquero']:
        errs.clear(); b,pg=boot(p); pg.goto('http://localhost/index.html'); pg.wait_for_function('!!window.__ev')
        pg.click(f'[data-engine={eng}]'); pg.click('#sampleDataBtn'); check(eng+' sample',until(pg,72))
        pg.evaluate('s=>window.__ev(s)',STEP); pg.wait_for_timeout(1500); n=rows(pg); check(eng+' step',n!='72',n)
        pg.click('#undoBtn'); check(eng+' undo',until(pg,72))
        pg.click('#redoBtn'); check(eng+' redo',until(pg,n))
        with pg.expect_download() as d: pg.evaluate("window.__ev(\"exportData('csv')\")")
        out=open(d.value.path(),encoding='utf-8-sig').read().strip().split('\n'); check(eng+' export csv',len(out)==int(n)+1,len(out))
        pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_selector('#resumeCard',state='visible',timeout=20000); check(eng+' resume card',True)
        for bad in ['constructor','toString','__proto__']:
            pg.set_input_files('#recipeFileInput',{'name':'r.json','mimeType':'application/json','buffer':json.dumps({'steps':[{'type':bad,'data':{}}]}).encode()})
        pg.wait_for_timeout(800); check(eng+' hostile recipe',not [e for e in errs if 'TypeError' in e],errs[-2:]); b.close()
        b,pg=boot(p); pg.goto('http://localhost/index.html'); pg.click(f'[data-engine={eng}]')
        pg.set_input_files('#fileInput',{'name':'f.csv','mimeType':'text/csv','buffer':b'a,b\n=1+1,00123\n'}); pg.click('text=Import f.csv')
        check(eng+' import',until(pg,1))
        with pg.expect_download() as d: pg.evaluate("window.__ev(\"exportData('csv')\")")
        out=open(d.value.path(),encoding='utf-8-sig').read(); check(eng+' formula guard and zeros',"'=1+1" in out and '00123' in out,repr(out)); b.close()
    for name,w,h,scheme in [('light',1280,800,'light'),('mobile',390,844,'dark')]:
        b,pg=boot(p,w,h,scheme); pg.goto('http://localhost/index.html'); pg.wait_for_timeout(1500); pg.screenshot(path=f'/tmp/h/{name}-welcome.png')
        pg.click('#sampleDataBtn'); until(pg,72); pg.wait_for_timeout(2500); pg.screenshot(path=f'/tmp/h/{name}-bench.png')
        check(name+' no sideways scroll',pg.evaluate('document.documentElement.scrollWidth<=innerWidth')); b.close()
sys.exit(0 if all(results) else 1)

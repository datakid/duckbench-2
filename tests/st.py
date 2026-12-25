from run import *
with sync_playwright() as p:
    for e in ['arquero','frame']:
        errs.clear(); b,pg=boot(p); pg.goto(f'http://localhost/index.html?selftest={e}&verbose')
        try: pg.wait_for_function("document.title.match(/pass|fail/i)||window.__selftest",timeout=90000)
        except Exception as x: print('timeout')
        print(e,pg.title()); print('\n'.join(x[:220] for x in errs if 'FAIL ' in x)[-3500:]); bad=globals().get('bad',0)+(not pg.title().startswith('PASS')); b.close()
sys.exit(1 if bad else 0)

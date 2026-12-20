# Optional developer test, not runtime dependency. Chromium + Playwright.
import subprocess, pathlib, csv, json, sys, tempfile
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cli=sys.argv[1];
with tempfile.TemporaryDirectory() as temp:
    for case,lo,hi in [('pressure_bench',1,2),('scalar_replay',.05,.2)]:
        subprocess.run([cli,'run','--case',case+':','--out',temp],cwd=root,check=True)
        subprocess.run([cli,'report','--case',case+':','--out',temp,'--from',str(lo),'--to',str(hi)],cwd=root,check=True)
        rows=[r for r in csv.DictReader(open(pathlib.Path(temp)/(case+'.csv'))) if lo<=float(r['time_s'])<=hi]
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page();errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
            page.set_content((pathlib.Path(temp)/(case+'.html')).read_text());assert page.locator('#time').get_attribute('max')==str(len(rows)-1)
            for k in [0,len(rows)-1]:
                page.locator('#time').evaluate('(e,k)=>{e.value=k;e.dispatchEvent(new Event("input"))}',k)
                assert page.locator('#values tr').first.locator('td').last.inner_text()==rows[k]['time_s']
            page.locator('#series').select_option(index=1);page.locator('#play').click();page.wait_for_timeout(200);assert page.locator('#play').inner_text()=='Pause';page.locator('#play').click();assert page.locator('#play').inner_text()=='Play';assert not errors,errors;browser.close()
        print(case,len(rows),'selected stored rows; Chromium slider/series/play checks passed')

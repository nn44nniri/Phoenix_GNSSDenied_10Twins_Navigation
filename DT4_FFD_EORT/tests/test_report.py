#!/usr/bin/env python3
"""Browser integration test using real stored frames, including playback and range rejection."""
import pathlib,subprocess,json
from playwright.sync_api import sync_playwright
P=pathlib.Path(__file__).resolve().parents[1]
cmd=[str(P/'build/ffd_eort'),'report','--case','dem','--from','1000','--to','3000','--time-unit','ms','--output','reports/dem_subset.html']
subprocess.run(cmd,cwd=P,check=True)
failed=subprocess.run([str(P/'build/ffd_eort'),'report','--case','dem','--from','999','--to','1000'],cwd=P,capture_output=True)
assert failed.returncode!=0
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
    results=[]
    for name,times in [('dem',[0,1,2,3,4]),('phoenix',[0,.03,.06,.09]),('dem_subset',[1,2,3])]:
        page=browser.new_page();err=[];page.on('pageerror',lambda e:err.append(str(e)));page.set_content((P/f'reports/{name}.html').read_text(),wait_until='load');page.wait_for_function('window.currentFrameIndex === 0');assert page.locator('#slider').get_attribute('max')==str(len(times)-1)
        hashes=[]
        for i,t in enumerate(times):
            page.locator('#slider').evaluate('(e,i)=>{e.value=i;e.dispatchEvent(new Event("input"))}',i);assert abs(page.evaluate('window.currentFrameTime')-t)<1e-8
            diag=json.loads(page.locator('#diag').inner_text());assert 'div_rms_s_inv' in diag
            hashes.append(page.locator('#view').evaluate('e=>e.toDataURL()'))
        assert len(set(hashes))>1,'canvas unchanged'
        page.locator('#layer').select_option('2');assert 'm/s' in page.locator('#range').inner_text();page.locator('#play').click();page.wait_for_timeout(300);page.locator('#stop').click();assert page.evaluate('window.currentFrameIndex')!=len(times)-1;assert not err,err
        results.append({'report':name,'times_s':times,'distinct_canvas_frames':len(set(hashes)),'layer_selection':True,'play_pause':True,'js_errors':err});page.close()
    browser.close()
print(json.dumps({'status':'PASS','range_rejection':True,'results':results},indent=2))

from pathlib import Path
import json, subprocess, tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    subprocess.run([str(root/'bin/sensor_health_twin'),'run','--case','fault_injection:','--output-dir',d,'--to','1','--save-every','2'],cwd=root,check=True)
    subprocess.run([str(root/'bin/sensor_health_twin'),'report','--case','fault_injection:','--output-dir',d,'--from','200','--to','600','--time-unit','ms'],cwd=root,check=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']); page=browser.new_page();page.set_default_timeout(3000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content((Path(d)/'fault_injection.html').read_text());rows=page.evaluate('data'); assert rows and all(.2<=r['time']<=.6 for r in rows);assert int(page.locator('#slider').get_attribute('max'))==len(rows)-1
        page.locator('#slider').evaluate('(e)=>{e.value=e.max;e.dispatchEvent(new Event("input"))}'); assert json.loads(page.locator('#details').inner_text())==rows[-1]
        page.locator('#slider').evaluate('(e)=>{e.value=0;e.dispatchEvent(new Event("input"))}');page.locator('#play').click();page.wait_for_timeout(150);page.locator('#play').click();assert int(page.locator('#slider').input_value())>0
        page.locator('#series').select_option('normalized_residual');assert not errors
        page=browser.new_page();page.set_default_timeout(3000);page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((root/'reports/sensor_replay.html').read_text());page.locator('#series').select_option('residual');assert all(r['residual'] is None for r in page.evaluate('data')); assert not errors
        browser.close(); print('Chromium: range, time-unit, decimation, slider, play/pause, series and missing values verified')

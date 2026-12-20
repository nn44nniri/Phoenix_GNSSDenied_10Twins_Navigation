from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
subprocess.run([str(root/'bin/energy_twin'),'report','--case','battery_bench:','--from','10','--to','20','--output','reports/range_test.html'],cwd=root,check=True)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((root/'reports/range_test.html').read_text());assert page.locator('#slider').get_attribute('max')=='10';assert '10 s' in page.locator('#time').inner_text();page.locator('#slider').fill('10');assert '20 s' in page.locator('#time').inner_text();page.locator('#slider').fill('0');page.locator('#play').click();page.wait_for_timeout(500);page.locator('#play').click();assert int(page.locator('#slider').input_value())>0;assert not errors,errors
 page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((root/'reports/energy_replay.html').read_text());assert 'soc_est: UNKNOWN' in page.locator('#values').inner_text();assert not errors,errors;browser.close();print('PASS browser range 10..20 s, slider endpoints, play/pause and missing replay SOC')

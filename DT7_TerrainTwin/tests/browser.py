from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for case in ['analytic_surface','dem_replay']:
  page=b.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
  page.set_content((root/'reports'/case/'report.html').read_text()); assert 't = 0 s' in page.locator('#time').inner_text()
  page.locator('#timeSlider').evaluate('(e)=>{e.value=35;e.dispatchEvent(new Event("input"))}');assert 't = 35 s' in page.locator('#time').inner_text();assert 'height:' in page.locator('#values').inner_text()
  page.select_option('#layer','slope');page.select_option('#series','aspect');assert not errs,errs
  page.click('#play');page.wait_for_timeout(450);page.click('#pause');assert page.locator('#timeSlider').input_value()!='35'
  page.select_option('#layer','DSM');assert 'unavailable' in page.locator('#legend').inner_text();assert not errs,errs
  page.select_option('#layer','height');page.screenshot(path=str(root/'reports'/case/'browser.png'),full_page=True);print(case,'slider, playback, layer, series, missing DSM, no JS errors PASS');page.close()
 b.close()

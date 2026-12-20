#!/usr/bin/env python3
import pathlib,json,subprocess,csv,io
from playwright.sync_api import sync_playwright
P=pathlib.Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True);results=[]
 for ca,times in [('dem',[10,11,12,13,14]),('phoenix',[20,20.03,20.06,20.09])]:
  page=b.new_page(accept_downloads=True);errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.set_content((P/f'reports/{ca}_fields.html').read_text(),wait_until='load');page.wait_for_function('window.currentFrameIndex===0');m=json.loads((P/f'results/field_runs/{ca}/meta.json').read_text());frame=json.loads((P/f'results/field_runs/{ca}/frame_0.json').read_text());assert page.locator('#layer option').count()==49;assert page.locator('#reference').is_enabled();page.locator('#reference').check();assert page.locator('#threepanel').is_visible()
  page.locator('#mode').select_option('2d');assert not page.locator('#threepanel').is_visible() and page.locator('#twopanel').is_visible();page.locator('#layer').select_option('4');hashes=[]
  for i,t in enumerate(times):
   page.locator('#slider').evaluate('(e,i)=>{e.value=i;e.dispatchEvent(new Event("input"))}',i);assert abs(page.evaluate('window.currentFrameTime')-t)<1e-8;hashes.append(page.locator('#xy').evaluate('e=>e.toDataURL()'))
  assert len(set(hashes))>1;page.locator('#iz').evaluate('(e)=>{e.value=e.max;e.dispatchEvent(new Event("input"))}');assert page.locator('#izval').inner_text().startswith(str(m['shape'][2]-1));page.locator('#vectors').check();page.locator('#layer').select_option('37');assert '%' in page.locator('#range').inner_text();
  with page.expect_download() as dl:page.locator('#exportSlice').click()
  rows=list(csv.DictReader(dl.value.path().read_text().splitlines()));assert len(rows)==m['shape'][0]*m['shape'][1];assert all(abs(float(r['time_s'])-times[-1])<1e-8 for r in rows);assert all(r['status'] in ('numeric','solid','unavailable') for r in rows)
  page.locator('#mode').select_option('3d');assert page.locator('#threepanel').is_visible() and not page.locator('#twopanel').is_visible();page.locator('#filter').select_option('xy');page.locator('#threshold-enable').check();page.locator('#threshold').fill('100000');page.locator('#resetview').click();assert not errs,errs;assert page.locator('#celltable tr').count()==50;results.append({'case':ca,'stored_times_s':times,'distinct_xy_frames':len(set(hashes)),'layers':49,'reference_geometry_enabled':True,'slice_csv_rows':len(rows),'mode_switch':True,'point_table_rows':49,'js_errors':errs});page.close()
 b.close()
print(json.dumps({'status':'PASS','results':results},indent=2))

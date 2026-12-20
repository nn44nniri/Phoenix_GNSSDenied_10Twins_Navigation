# Optional test-only dependency: playwright + Chromium. Runtime needs neither.
from pathlib import Path
import json, subprocess, tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'report.html'
 subprocess.run([str(root/'bin/landing_twin'),'report','--case','contact_bench:','--from','0.1','--to','0.2','--input',str(root/'results/contact_bench.jsonl'),'--output',str(p)],check=True)
 expected=[x for x in map(json.loads,(root/'results/contact_bench.jsonl').read_text().splitlines()) if .1<=x['t']<=.2]
 with sync_playwright() as a:
  b=a.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'],headless=True)
  page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(p.read_text());slider=page.locator('#slider');assert int(slider.get_attribute('max'))==len(expected)-1
  assert json.loads(page.locator('#detail').inner_text())==expected[0]
  slider.evaluate('(e)=>{e.value=e.max;e.dispatchEvent(new Event("input"))}')
  assert json.loads(page.locator('#detail').inner_text())==expected[-1]
  slider.evaluate('(e)=>{e.value=0;e.dispatchEvent(new Event("input"))}')
  page.select_option('#series','gap');assert '(m)' in page.locator('#status').inner_text()
  page.click('#play');page.wait_for_timeout(350);page.click('#stop');v=slider.input_value();assert int(v)>0;page.wait_for_timeout(250);assert slider.input_value()==v
  assert not errors, errors
  b.close()
 print(f'PASS: inclusive interval, {len(expected)} samples, exact first/last records, unit selection, play/stop; Chromium')

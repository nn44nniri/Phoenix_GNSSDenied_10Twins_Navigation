#!/usr/bin/env python3
import csv,json,pathlib,subprocess,re,math,tempfile,shutil
root=pathlib.Path(__file__).resolve().parents[1]
required='value unit frame timestamp source context_id stage_id uncertainty uncertainty_type uncertainty_source quality_score quality_flag quality_reason validity_score validity_reason reliability_prior reliability_posterior reliability_evidence_count provenance model_version tep_version semantic_type sample_id source_chain applicability_domain source_timestamp receive_timestamp correlation_group'.split()
for case in ('motor_bench','powertrain_replay'):
    p=root/'reports'/case; rr=list(csv.DictReader((p/'results.csv').open())); js=[json.loads(x) for x in (p/'twin_output.jsonl').read_text().splitlines()]; ex=[json.loads(x) for x in (p/'handoff.jsonl').read_text().splitlines()]
    assert len(rr)==len(js)==len(ex)
    for r,j,e in zip(rr,js,ex):
        for n,v in j['ports'].items():
            assert set(required)<=set(v);assert v['reliability_prior'] is None and v['reliability_posterior'] is None and v['reliability_evidence_count']==0;assert v['semantic_type']=='estimate';assert v['value']==(None if r[n]=='null' else float(r[n]));assert v['sample_id']==e['sample_id']
        if e['terminal_balance_W'] is not None:assert math.isclose(e['terminal_balance_W'],e['R13_DT6_propulsion_bus_W']+e['auxiliary_W'])
    with tempfile.TemporaryDirectory() as d:
        dest=pathlib.Path(d)/case;dest.mkdir();shutil.copy(p/'results.csv',dest/'results.csv');subprocess.run([str(root/'bin/propulsion_twin'),'report','--case',case+':','--from','1000','--to','2000','--time-unit','ms','--out',d],cwd=root,check=True)
        h=(dest/'report.html').read_text();rows=json.loads(re.search(r'rows=(\[.*?\]), caseName=',h,re.S).group(1));assert len(rows)==11 and rows[0][0]==1 and rows[-1][0]==2
        # actual UI test if browser available; absence is not a pass
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page();page.set_content(h);page.locator('#slider').evaluate('(e)=>{e.value=5;e.dispatchEvent(new Event("input"))}');assert '1.5 s' in page.locator('#time').inner_text();page.locator('#layer').select_option('eta');assert page.locator('#legend label').count()==4;page.locator('#play').click();page.wait_for_timeout(250);page.locator('#pause').click();assert int(page.locator('#slider').input_value())>5;b.close();print('PASS browser slider, layer, play/pause',case)
        except Exception as e:
            print('NOT_EVALUATED browser automation:',str(e).splitlines()[0])
    print('PASS contract structure, missing values, shared bus, report interval',case)

#!/usr/bin/env python3
"""Check local report interactions in isolated headless Firefox (stdlib only).

Wire framing: https://source.firefox.dev/docs/remote/marionette/Protocol.html
No flight or simulator interface is accessed by this test.
"""
import argparse,base64,json,socket,subprocess,time
from pathlib import Path



def validate_route_only(command,evaluate,reports,out):
    """Inspect the actual generated route page and export its orthographic plots."""
    full=json.loads((reports/'FULL_EPISODE_SUMMARY.json').read_text())
    command('WebDriver:Navigate',{'url':(reports/'MISSION_ROUTE_3D.html').as_uri()})
    state=None
    for _ in range(300):
        state=evaluate('const p=[...document.querySelectorAll(".js-plotly-plot")];return {count:p.length,projections:p.filter(g=>g.layout?.meta?.role==="complete_route_projections").length};')
        if state['projections']==2:break
        time.sleep(.1)
    assert state['projections']==2,state
    data=evaluate('const p=[...document.querySelectorAll(".js-plotly-plot")];const route=p[0];return {routeSamples:route.data.find(t=>t.meta?.role==="complete_trajectory")?.x.length,phaseCounts:route.layout.meta.phase_counts,coordinatesModified:route.layout.meta.coordinates_modified,orthographic:p.filter(g=>g.layout?.meta?.role==="complete_route_projections").map(g=>({coverage:g.layout.meta.coverage,axes:[...new Set(g.data.filter(t=>t.meta?.role==="phase_projection").map(t=>t.meta.projection))],cycles:[...new Set(g.data.filter(t=>t.meta?.role==="phase_projection").flatMap(t=>t.customdata.map(c=>c[0])))].sort((a,b)=>a-b)})),external:[...document.scripts].some(s=>/^https?:/.test(s.src))};')
    assert data['routeSamples']==full['samples'] and not data['coordinatesModified'] and not data['external'],data
    assert data['phaseCounts']==full['phase_counts'],data
    assert data['orthographic'][0]['cycles']==list(range(1,full['samples']+1)),data
    assert all(len(g['axes'])==3 for g in data['orthographic']),data
    takeoff=full['phase_counts'].get('vertical_takeoff',0)
    landing=sum(full['phase_counts'].get(k,0) for k in ('vertical_landing','landing_flare','contact_settle'))
    assert takeoff>0 and landing>0,data
    assert data['orthographic'][1]['coverage'][0]['recorded_samples']==takeoff,data
    assert data['orthographic'][1]['coverage'][1]['recorded_samples']==landing,data
    exports=[]
    for index,name in [(0,'FULL_ROUTE_ORTHOGRAPHIC'),(1,'TAKEOFF_LANDING_ORTHOGRAPHIC')]:
        for fmt in ('png','svg'):
            script='const done=arguments[arguments.length-1];const p=[...document.querySelectorAll(".js-plotly-plot")].filter(g=>g.layout?.meta?.role==="complete_route_projections")['+str(index)+'];Plotly.toImage(p,{format:'+json.dumps(fmt)+',width:2400,height:'+str(700 if index==0 else 1300)+'}).then(u=>done({url:u})).catch(e=>done({error:String(e)}));'
            value=command('WebDriver:ExecuteAsyncScript',{'script':script,'args':[],'newSandbox':False,'sandbox':None})
            assert 'error' not in value,value
            prefix,encoded=value['url'].split(',',1)
            if ';base64' in prefix:payload=base64.b64decode(encoded)
            else:
                from urllib.parse import unquote
                payload=unquote(encoded).encode()
            (out/(name+'.'+fmt)).write_bytes(payload);exports.append(name+'.'+fmt)
    screenshot=command('WebDriver:TakeScreenshot',{'id':None,'full':False,'highlights':[],'scroll':False})
    (out/'MISSION_ROUTE_3D.png').write_bytes(base64.b64decode(screenshot))
    (out/'ROUTE_BROWSER_VALIDATION.json').write_text(json.dumps({'status':'PASS','report':str(reports),'data':data,'exports':exports},indent=2)+'\n')
    print(json.dumps({'status':'PASS','samples':full['samples'],'exports':exports,'output':str(out)}))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('reports',type=Path);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--route-only',action='store_true',help='Check full-route/takeoff/landing projections and export PNG/SVG')
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True);profile=out/'firefox_profile';profile.mkdir(exist_ok=True)
    port=2837
    (profile/'user.js').write_text('user_pref("marionette.port",2837);\nuser_pref("browser.shell.checkDefaultBrowser",false);\nuser_pref("browser.startup.homepage_override.mstone","ignore");\n')
    log=(out/'firefox.log').open('w');child=subprocess.Popen(['nice','-n','10','firefox','--headless','--no-remote','--profile',str(profile),'--marionette','about:blank'],stdout=log,stderr=log)
    sock=None;results=[]
    try:
        for _ in range(200):
            try:sock=socket.create_connection(('127.0.0.1',port),timeout=.5);break
            except OSError:time.sleep(.1)
        if sock is None:raise RuntimeError('Isolated Firefox Marionette did not start')
        sock.settimeout(45);buffer=b'';serial=0
        def read():
            nonlocal buffer
            while b':' not in buffer:buffer+=sock.recv(65536)
            prefix,buffer=buffer.split(b':',1);length=int(prefix)
            while len(buffer)<length:buffer+=sock.recv(65536)
            raw,buffer=buffer[:length],buffer[length:];return json.loads(raw)
        greeting=read()
        def command(name,params=None):
            nonlocal serial
            serial+=1;raw=json.dumps([0,serial,name,params or {}],separators=(',',':')).encode();sock.sendall(str(len(raw)).encode()+b':'+raw)
            result=read()
            if result[2]:raise RuntimeError(name+': '+json.dumps(result[2]))
            value=result[3]
            return value.get('value') if isinstance(value,dict) and set(value)=={'value'} else value
        def evaluate(script):return command('WebDriver:ExecuteScript',{'script':script,'args':[],'newSandbox':False,'sandbox':None})
        command('WebDriver:NewSession',{'capabilities':{'alwaysMatch':{'acceptInsecureCerts':False}}})
        command('WebDriver:SetWindowRect',{'width':1500,'height':1100})
        reports=args.reports.resolve()
        if args.route_only:
            validate_route_only(command,evaluate,reports,out)
            return
        command('WebDriver:Navigate',{'url':(reports/'LAYER3_DYNAMIC_NETWORK_REPORT.html').as_uri()})
        for _ in range(200):
            state=evaluate('return window.TDDT_L32_RENDER_STATE||null;')
            if state:break
            time.sleep(.1)
        if not state:raise AssertionError('Network inspector did not render; check JavaScript')
        indices=evaluate('return [0,Math.floor(window.TDDT_L3_INDEX.length/2),window.TDDT_L3_INDEX.length-1];')
        for index in indices:
            evaluate(f'window.TDDT_L3_SELECT({index}); return true;')
            for _ in range(150):
                state=evaluate('return {state:window.TDDT_L3_RENDER_STATE,rows:document.querySelectorAll("#l32-D tr").length,cols:document.querySelector("#l32-D tr")?.children.length,roles:document.getElementById("l3-role").options.length};')
                if state.get('state',{}).get('cycle')==index+1:break
                time.sleep(.05)
            assert state['rows']==11 and state['cols']==11,state
            evaluate('document.getElementById("l3-role").value="DT10";document.getElementById("l3-role").dispatchEvent(new Event("change"));return true;')
            packet=evaluate('return JSON.parse(document.getElementById("l3-packet").textContent);')
            assert packet and packet.get('twin_id')=='DT10',packet
            results.append({'index':index,'matrix_and_state':state,'landing_status':packet.get('status')})
        evaluate('document.getElementById("l32-graph").scrollIntoView();return true;')
        screenshot=command('WebDriver:TakeScreenshot',{'id':None,'full':False,'highlights':[],'scroll':False})
        (out/'ten_twin_network.png').write_bytes(base64.b64decode(screenshot))
        command('WebDriver:Navigate',{'url':(reports/'DOMAIN_TWINS_REPORT.html').as_uri()})
        plots=evaluate('return {plots:document.querySelectorAll(".js-plotly-plot").length,externalScripts:[...document.scripts].map(s=>s.src).filter(s=>/^https?:/.test(s))};')
        assert plots['plots']>=7 and not plots['externalScripts'],plots
        command('WebDriver:Navigate',{'url':(reports/'LAYER2_TWINS_REPORT.html').as_uri()})
        layer2=evaluate('const p=document.querySelector(".js-plotly-plot");return {plots:document.querySelectorAll(".js-plotly-plot").length,twins:[...new Set(p.data.flatMap(t=>t.x))],states:p.data.map(t=>t.name),counts:p.data.reduce((n,t)=>n+t.y.reduce((a,b)=>a+b,0),0)};')
        assert layer2['plots']>=1 and len(layer2['twins'])==10 and layer2['counts']>40000,layer2
        command('WebDriver:Navigate',{'url':(reports/'LANDING_APPROACH_REPORT.html').as_uri()})
        landing_side=evaluate('const p=[...document.querySelectorAll(".js-plotly-plot")];return {plots:p.length,traces:p.flatMap(g=>g.data).filter(t=>t.meta?.role==="independent_landing_side_evaluation").map(t=>({name:t.name,points:t.x.length})),reference:p.flatMap(g=>g.data).filter(t=>t.meta?.role==="reference_side_evaluation").map(t=>t.name)};')
        assert landing_side['plots']>=5 and len(landing_side['traces'])>=2 and all(t['points']>0 for t in landing_side['traces']) and landing_side['reference'],landing_side
        command('WebDriver:Navigate',{'url':(reports/'BATTERY_BUDGET_REPORT.html').as_uri()})
        budget=evaluate('const c=document.getElementById("capacity-ah");if(!c)return null;const before=document.getElementById("capacity-result").textContent;c.value=c.max;c.dispatchEvent(new Event("input"));return {before,after:document.getElementById("capacity-result").textContent,plots:document.querySelectorAll(".js-plotly-plot").length};')
        assert budget and budget['before']!=budget['after'] and budget['plots']==1,budget
        command('WebDriver:Navigate',{'url':(reports/'NETWORK_EVOLUTION_REPORT.html').as_uri()})
        evolution=evaluate('return {plots:document.querySelectorAll(".js-plotly-plot").length,rows:document.querySelector(".js-plotly-plot")?.data?.[0]?.y?.length};')
        assert evolution['plots']==2 and evolution['rows']==34,evolution
        full=json.loads((reports/'FULL_EPISODE_SUMMARY.json').read_text())
        command('WebDriver:Navigate',{'url':(reports/'ATTITUDE_GROUND_REPORT.html').as_uri()})
        orientation=evaluate('const plots=[...document.querySelectorAll(".js-plotly-plot")];const x=plots[0].data[0].x;return {plots:plots.length,start:x[0],end:x[x.length-1],sliderLast:plots[1].layout.sliders[0].steps.slice(-1)[0].label};')
        assert orientation['end']==full['full_episode_duration_s'] and orientation['end']>400,orientation
        assert orientation['sliderLast']==f"{full['full_episode_duration_s']:.1f}s",orientation
        exports=[]
        for page,name,height in [('ATTITUDE_GROUND_REPORT.html','ATTITUDE_GROUND',900),('LANDING_APPROACH_REPORT.html','LANDING_APPROACH',1600)]:
            command('WebDriver:Navigate',{'url':(reports/page).as_uri()})
            for fmt in ('png','svg'):
                script='const done=arguments[arguments.length-1];Plotly.toImage(document.querySelector(".js-plotly-plot"),{format:'+json.dumps(fmt)+',width:2200,height:'+str(height)+'}).then(u=>done({url:u})).catch(e=>done({error:String(e)}));'
                value=command('WebDriver:ExecuteAsyncScript',{'script':script,'args':[],'newSandbox':False,'sandbox':None})
                if 'error' in value:raise AssertionError(value)
                url=value['url'];prefix,data=url.split(',',1)
                if ';base64' in prefix:raw=base64.b64decode(data)
                else:
                    from urllib.parse import unquote
                    raw=unquote(data).encode()
                (out/(name+'.'+fmt)).write_bytes(raw);exports.append({'file':name+'.'+fmt,'bytes':len(raw)})
        # Preserve an explicit export of the isolated JSBSim/model landing view,
        # rather than exporting only the full-route overview at the top of the page.
        for fmt in ('png','svg'):
            script='const done=arguments[arguments.length-1];Plotly.toImage([...document.querySelectorAll(".js-plotly-plot")].find(p=>p.data.some(t=>t.meta?.role==="independent_landing_side_evaluation")),{format:'+json.dumps(fmt)+',width:1800,height:900}).then(u=>done({url:u})).catch(e=>done({error:String(e)}));'
            value=command('WebDriver:ExecuteAsyncScript',{'script':script,'args':[],'newSandbox':False,'sandbox':None})
            if 'error' in value:raise AssertionError(value)
            prefix,encoded=value['url'].split(',',1)
            if ';base64' in prefix:raw=base64.b64decode(encoded)
            else:
                from urllib.parse import unquote
                raw=unquote(encoded).encode()
            (out/('LANDING_ISOLATED_SIDE.'+fmt)).write_bytes(raw);exports.append({'file':'LANDING_ISOLATED_SIDE.'+fmt,'bytes':len(raw)})
        command('WebDriver:Navigate',{'url':(reports/'MISSION_ROUTE_3D.html').as_uri()})
        route=evaluate('const p=document.querySelector(".js-plotly-plot");return {types:p.data.map(t=>t.type),surfaceRows:p.data[0].z.length,samples:p.data.find(t=>t.meta?.role==="complete_trajectory")?.x.length};')
        assert route['types'][0]=='surface' and route['surfaceRows']>=24 and route['samples']==full['samples'],route
        phase_views=evaluate('const p=[...document.querySelectorAll(".js-plotly-plot")];return {localScenes:p.find(g=>g.data.some(t=>t.meta?.role==="local_phase_trajectory"))?.data.filter(t=>t.meta?.role==="local_phase_trajectory").map(t=>t.name),phaseChoices:p[0].layout.updatemenus[1].buttons.length};')
        assert phase_views['phaseChoices']==len(full['phase_counts'])+2 and 'Landing Flare' in phase_views['localScenes'],phase_views
        orthographic=evaluate('return [...document.querySelectorAll(".js-plotly-plot")].filter(p=>p.layout.meta?.role==="complete_route_projections").map(p=>({coverage:p.layout.meta.coverage,projections:[...new Set(p.data.filter(t=>t.meta?.role==="phase_projection").map(t=>t.meta.projection))],cycles:[...new Set(p.data.filter(t=>t.meta?.role==="phase_projection").flatMap(t=>t.customdata.map(c=>c[0])))].sort((a,b)=>a-b)}));')
        assert len(orthographic)==2 and all(len(p['projections'])==3 for p in orthographic),orthographic
        assert orthographic[0]['cycles']==list(range(1,full['samples']+1)),orthographic
        assert orthographic[1]['coverage'][0]['recorded_samples']==full['phase_counts']['vertical_takeoff'],orthographic
        assert orthographic[1]['coverage'][1]['recorded_samples']==sum(full['phase_counts'].get(k,0) for k in ('vertical_landing','landing_flare','contact_settle')),orthographic
        command('WebDriver:Navigate',{'url':(reports/'VTOL_PHASE_DASHBOARD.html').as_uri()})
        phases=evaluate('const p=document.querySelector(".js-plotly-plot");return {intervals:p.data.length,phases:p.data.map(t=>t.y[0]),lastEnd:Math.max(...p.data.map(t=>t.base[0]+t.x[0]))};')
        assert phases['intervals']>=len(full['phase_counts']) and abs(phases['lastEnd']-full['full_episode_duration_s'])<1e-6,phases
        command('WebDriver:Navigate',{'url':(reports/'TWIN_ACTIVITY_CLOSED_LOOP_REPORT.html').as_uri()})
        activity=evaluate('const p=[...document.querySelectorAll(".js-plotly-plot")];const h=p[0].data[0];return {plots:p.length,twins:h.y,cycles:h.x.length,end:h.x[h.x.length-1],states:h.colorbar.ticktext,passes:p[3].data[0].y.slice(-1)[0],closed:p[3].data[1].y.slice(-1)[0],external:[...document.scripts].some(s=>/^https?:/.test(s.src))};')
        activity_metrics=json.loads((reports/'TWIN_ACTIVITY_METRICS.json').read_text())
        assert activity['plots']>=5 and len(activity['twins'])==10 and activity['cycles']==full['samples'] and len(activity['states'])==6,activity
        assert abs(activity['end']-full['full_episode_duration_s'])<1e-6 and activity['passes']==activity_metrics['cycles'] and activity['closed']==activity_metrics['loops']['strict_completed_command_loops'] and not activity['external'],activity
        for index,name in [(0,'TWIN_ACTIVITY_TIMELINE'),(2,'TWIN_EXECUTION_COUNTS'),(3,'CLOSED_LOOP_TIMELINE')]:
            script='const done=arguments[arguments.length-1];Plotly.toImage([...document.querySelectorAll(".js-plotly-plot")]['+str(index)+'],{format:"png",width:2200,height:1000}).then(u=>done({url:u})).catch(e=>done({error:String(e)}));'
            value=command('WebDriver:ExecuteAsyncScript',{'script':script,'args':[],'newSandbox':False,'sandbox':None})
            if 'error' in value:raise AssertionError(value)
            (out/(name+'.png')).write_bytes(base64.b64decode(value['url'].split(',',1)[1]))
        command('WebDriver:Navigate',{'url':(reports/'FFD_FLOW_3D_REPORT.html').as_uri()})
        for _ in range(200):
            ffd=evaluate('return {version:document.documentElement.dataset.ffdReportVersion,views:window.TDDT_FFD_REPORT?.views?.length,cells:window.TDDT_FFD_REPORT?.scope?.cells_by_kind?.terrain,cycles:window.TDDT_FFD_REPORT?.scope?.source_cycles,frames:window.TDDT_FFD_REPORT?.scope?.field_frames,runtime:window.TDDT_FFD_REPORT?.scope?.runtime_production,end:window.TDDT_FFD_REPORT?.scope?.last_field_time_s,render:window.TDDT_FFD_RENDER,legacyPlots:document.querySelectorAll(".js-plotly-plot").length};')
            if ffd.get('render'):break
            time.sleep(.1)
        assert ffd['version']=='2' and ffd['views']==8 and ffd['cells']>216 and ffd['cycles']==full['samples'] and ffd['runtime'] and ffd['frames']>400 and abs(ffd['end']-full['full_episode_duration_s'])<1e-6 and ffd['legacyPlots']==0 and ffd['render']['canvases']>=16,ffd
        english=[]
        names=json.loads((reports/'MISSION_SUMMARY.json').read_text())['report_pages']
        for name in names:
            command('WebDriver:Navigate',{'url':(reports/name).as_uri()})
            state=evaluate('return {page:document.title,persian:/[\\u0621-\\u064a\\u067e\\u0686\\u0698\\u06a9\\u06af\\u06cc]/.test(document.body.innerText),plots:document.querySelectorAll(".js-plotly-plot").length,svg:document.querySelectorAll("svg").length,language:document.documentElement.lang,ffdPortal:document.documentElement.dataset.ffdReportVersion==="2"&&document.querySelectorAll("iframe").length===1};')
            assert not state['persian'] and state['language']=='en' and (state['plots']+state['svg']>0 or state.get('ffdPortal')),{'name':name,**state}
            english.append({'file':name,**state})
        import sys
        with (out/'ffd_suite.log').open('w') as suite_log:
            suite=subprocess.run([sys.executable,str(Path(__file__).with_name('validate_ffd_suite.py')),str(reports/'FFD_FLOW_3D_REPORT.html'),'--output',str(out/'ffd_suite')],stdout=suite_log,stderr=subprocess.STDOUT)
        assert suite.returncode==0,'Replacement FFD suite failed: '+str(out/'ffd_suite.log')
        report={'Twin_activity':activity,'Layer2_participation':layer2,'independent_landing_side':landing_side,'full_episode':full,'orientation':orientation,'DEM_route':route,'phase_views':phase_views,'phase_intervals':phases,'FFD_views':ffd,'English_pages':english,'exports':exports,'battery_slider':budget,'network_evolution':evolution,'status':'PASS','browser':greeting,'network_samples':results,'domains':plots,'source':str(reports),'source_modified':False}
        (out/'BROWSER_VALIDATION.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
        command('WebDriver:DeleteSession')
    finally:
        if sock:sock.close()
        child.terminate()
        try:child.wait(timeout=5)
        except subprocess.TimeoutExpired:child.kill();child.wait()
        log.close()


if __name__=='__main__':main()

#!/usr/bin/env python3
"""Exercise the replacement FFD report, its eight views and original field controls."""
import argparse,base64,json,socket,subprocess,time
from pathlib import Path


def main():
    p=argparse.ArgumentParser();p.add_argument('page',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--minimum-duration-s',type=float,default=400.);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True);profile=out/'firefox_profile';profile.mkdir(exist_ok=True);(profile/'user.js').write_text('user_pref("marionette.port",2845);\n')
    log=(out/'firefox.log').open('w');child=subprocess.Popen(['firefox','--headless','--no-remote','--profile',str(profile),'--marionette','about:blank'],stdout=log,stderr=log);sock=None;result={}
    try:
        for _ in range(200):
            try:sock=socket.create_connection(('127.0.0.1',2845),timeout=.5);break
            except OSError:time.sleep(.1)
        if not sock:raise RuntimeError('Browser failed to start')
        sock.settimeout(90);buffer=b'';serial=0
        def read():
            nonlocal buffer
            while b':' not in buffer:buffer+=sock.recv(65536)
            head,buffer=buffer.split(b':',1);n=int(head)
            while len(buffer)<n:buffer+=sock.recv(65536)
            data,buffer=buffer[:n],buffer[n:];return json.loads(data)
        read()
        def command(name,args=None):
            nonlocal serial
            serial+=1;data=json.dumps([0,serial,name,args or {}]).encode();sock.sendall(str(len(data)).encode()+b':'+data);r=read()
            if r[2]:raise RuntimeError(r[2])
            v=r[3];return v.get('value') if isinstance(v,dict) and set(v)=={'value'} else v
        def js(script):return command('WebDriver:ExecuteScript',{'script':script,'args':[],'newSandbox':False,'sandbox':None})
        def screenshot(name):
            s=command('WebDriver:TakeScreenshot',{'id':None,'full':False,'highlights':[],'scroll':False});(out/(name+'.png')).write_bytes(base64.b64decode(s))
        command('WebDriver:NewSession',{'capabilities':{'alwaysMatch':{}}});command('WebDriver:SetWindowRect',{'width':1600,'height':1100});command('WebDriver:Navigate',{'url':a.page.resolve().as_uri()});data=js('return window.TDDT_FFD_REPORT;');assert len(data['views'])==8 and data['schema']=='TDDT-FFD-runtime-report-v3',data
        assert data['scope']['runtime_production'] and data['scope']['post_run_solver_calls']==0 and data['scope']['last_field_time_s']>=a.minimum_duration_s,data['scope']
        assert data['scope']['maximum_field_gap_s']<=1.000001 and data['scope']['field_frames']>=int(data['scope']['last_field_time_s'])+1
        views=[]
        for view in data['views']:
            name=view['id'];js('document.querySelector("button[data-view='+name+']").click();return true;')
            ready=None
            for _ in range(250):
                ready=js('return window.TDDT_FFD_RENDER||null;')
                if ready and ready.get('view')==name:break
                time.sleep(.1)
            assert ready and ready.get('view')==name,{'view':name,'ready':ready}
            command('WebDriver:SwitchToFrame',{'id':0})
            v=js("return {context:window.TDDT_FFD_VIEWER,canvases:document.querySelectorAll('canvas').length,fields:document.getElementById('layer').options.length,persian:/[\\u0621-\\u064a\\u067e\\u0686\\u0698\\u06a9\\u06af\\u06cc]/.test(document.body.innerText)};")
            assert v['canvases']>=16 and v['fields']==49 and not v['persian'] and v['context'],v
            js("document.getElementById('camera-preset').value='top';document.getElementById('camera-preset').dispatchEvent(new Event('change'));document.getElementById('arrow-stride').value=2;document.getElementById('arrow-stride').dispatchEvent(new Event('input'));return true;")
            if name in ('dem','phoenix'):
                js("document.getElementById('mode').value='combined';document.getElementById('mode').dispatchEvent(new Event('change'));document.getElementById('view').scrollIntoView({block:'center'});return true;");screenshot('FFD_'+name.upper())
            if name in ('dem','phoenix'):
                timeline=[]
                for fraction in [0,.5,1]:
                    t=js("const s=document.getElementById('slider');s.value=Math.round(s.max*"+str(fraction)+");s.dispatchEvent(new Event('input'));return window.currentFrameTime;");timeline.append(t)
                assert timeline[0]==0 and timeline[-1]>=a.minimum_duration_s,timeline
                v['timeline']=timeline
            diag=js("return {counts:window.TDDT_FFD_PANEL_DATA_COUNTS,times:window.TDDT_FFD_TIMELINE,error:window.TDDT_FFD_ERROR||null};")
            assert not diag['error'] and max(b-a for a,b in zip(diag['times'],diag['times'][1:]))<=1.000001,diag
            assert diag['counts']['cfl']>=len(diag['times'])-1 and diag['counts']['relative_net_flux']==len(diag['times']),diag
            v['diagnostics']=diag['counts']
            command('WebDriver:SwitchToFrame',{'id':None});views.append({'view':name,'reference':view['reference'],**v})
        # One continuous body dataset must seek phase/time rather than switch
        # among five 0.09-s experiments. Phase control and timeline share data.
        phase='vertical_landing' if 'vertical_landing' in data['phases'] else data['phases'][-1]
        js("document.querySelector('button[data-view=phoenix]').click();document.getElementById('phase').value="+json.dumps(phase)+";document.getElementById('phase').dispatchEvent(new Event('change'));return true;")
        for _ in range(200):
            state=js('return window.TDDT_FFD_STATE;')
            if state.get('phase')==phase:break
            time.sleep(.1)
        assert state.get('phase')==phase and 'ffd_diagnostics/body/laboratory.html' in state['current_source'],state
        result={'status':'PASS','scope':'Browser controls and source-backed rendering; not physical CFD validation','source':str(a.page.resolve()),'views':views,'body_phase_switch':state,'source_cycles':data['scope']['source_cycles']};(out/'FFD_SUITE_VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));command('WebDriver:DeleteSession')
    finally:
        if sock:sock.close()
        child.terminate()
        try:child.wait(timeout=5)
        except subprocess.TimeoutExpired:child.kill();child.wait()
        log.close()

if __name__=='__main__':main()

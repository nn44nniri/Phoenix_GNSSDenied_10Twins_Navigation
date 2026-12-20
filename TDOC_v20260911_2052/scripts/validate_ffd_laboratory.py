#!/usr/bin/env python3
"""Exercise the original FFD laboratory controls with real generated mission data."""
import argparse,base64,json,socket,subprocess,time
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('page',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--body-cases',type=Path);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True);profile=out/'firefox_profile';profile.mkdir(exist_ok=True);port=2841
    (profile/'user.js').write_text(f'user_pref("marionette.port",{port});\nuser_pref("browser.shell.checkDefaultBrowser",false);\n')
    log=(out/'firefox.log').open('w');child=subprocess.Popen(['firefox','--headless','--no-remote','--profile',str(profile),'--marionette','about:blank'],stdout=log,stderr=log);sock=None
    try:
        for _ in range(150):
            try:sock=socket.create_connection(('127.0.0.1',port),timeout=.5);break
            except OSError:time.sleep(.1)
        if sock is None:raise RuntimeError('Isolated Firefox did not start')
        sock.settimeout(45);buffer=b'';serial=0
        def read():
            nonlocal buffer
            while b':' not in buffer:buffer+=sock.recv(65536)
            prefix,buffer=buffer.split(b':',1);n=int(prefix)
            while len(buffer)<n:buffer+=sock.recv(65536)
            data,buffer=buffer[:n],buffer[n:];return json.loads(data)
        read()
        def command(name,args=None):
            nonlocal serial
            serial+=1;data=json.dumps([0,serial,name,args or {}]).encode();sock.sendall(str(len(data)).encode()+b':'+data);result=read()
            if result[2]:raise RuntimeError(result[2])
            value=result[3];return value.get('value') if isinstance(value,dict) and set(value)=={'value'} else value
        def js(value):return command('WebDriver:ExecuteScript',{'script':value,'args':[],'newSandbox':False,'sandbox':None})
        command('WebDriver:NewSession',{'capabilities':{'alwaysMatch':{}}});command('WebDriver:SetWindowRect',{'width':1550,'height':1050});command('WebDriver:Navigate',{'url':a.page.resolve().as_uri()})
        state=None
        for _ in range(150):
            state=js('return window.TDDT_MISSION_LAB||null;')
            if state:break
            time.sleep(.1)
        runtime=bool(state and state.get('source_kind')=='ACTUAL_DT4_RUNTIME_FIELDS')
        assert state and (state['cell_count']>216 if runtime else state['cell_count']==216),state
        if runtime:assert state['runtime_production'] and state['post_run_solver_calls']==0 and state['field_frames']>400,state
        selections=[]
        for fraction in [0,.5,1]:
            v=js(f"const s=document.getElementById('slider');s.value=Math.round(Number(s.max)*{fraction});s.dispatchEvent(new Event('input'));return {{index:window.currentFrameIndex,time:window.currentFrameTime,phase:document.getElementById('mission-phase').value,canvas:document.querySelectorAll('canvas').length,channels:document.getElementById('layer').options.length,context:document.getElementById('mission-sample').textContent}};")
            assert v['canvas']>=16 and v['channels']==49 and v['context'],v
            selections.append(v)
        assert selections[0]['time']==0 and selections[-1]['time']>400,selections
        for mode in ['2d','3d','combined']:
            js("document.getElementById('mode').value="+json.dumps(mode)+";document.getElementById('mode').dispatchEvent(new Event('change'));return true;")
        phase=js("const p=document.getElementById('mission-phase');p.value='vertical_landing';p.dispatchEvent(new Event('change'));return JSON.parse(document.getElementById('mission-sample').textContent);")
        assert 'descent' in phase['phase'].lower(),phase
        controls=js("document.getElementById('filter').value='xz';document.getElementById('filter').dispatchEvent(new Event('change'));document.getElementById('pi').value=1;document.getElementById('inspect').click();return {point:document.getElementById('pointcoords').textContent,stats:document.getElementById('stats').textContent,persian:/[\\u0621-\\u064a\\u067e\\u0686\\u0698\\u06a9\\u06af\\u06cc]/.test(document.body.innerText)};")
        assert controls['point'] and controls['stats'] and not controls['persian'],controls
        png=command('WebDriver:TakeScreenshot',{'id':None,'full':False,'highlights':[],'scroll':False});(out/'FFD_MISSION_LAB.png').write_bytes(base64.b64decode(png))
        js("document.getElementById('filter').value='all';document.getElementById('filter').dispatchEvent(new Event('change'));document.getElementById('view').scrollIntoView({block:'center'});return true;")
        png=command('WebDriver:TakeScreenshot',{'id':None,'full':False,'highlights':[],'scroll':False});(out/'FFD_MISSION_FIELD_3D.png').write_bytes(base64.b64decode(png))
        bodies=[]
        if runtime:
            page=a.body_cases/'body/laboratory.html';assert page.is_file(),page
            command('WebDriver:Navigate',{'url':page.resolve().as_uri()})
            for _ in range(300):
                ready=js('return window.TDDT_FFD_RUNTIME_READY||false;')
                if ready:break
                time.sleep(.1)
            assert ready,js('return window.TDDT_FFD_ERROR||null;')
            selections=[]
            for fraction in (0,.5,1):
                v=js("const s=document.getElementById('slider');s.value=Math.round(Number(s.max)*"+str(fraction)+");s.dispatchEvent(new Event('input'));return {time:window.currentFrameTime,frames:Number(s.max)+1,channels:document.getElementById('layer').options.length,canvas:document.querySelectorAll('canvas').length,counts:window.TDDT_FFD_PANEL_DATA_COUNTS};")
                assert v['frames']>400 and v['channels']==49 and v['canvas']>=16 and v['counts']['cfl']>=v['frames']-1,v
                selections.append(v)
            assert selections[0]['time']==0 and selections[-1]['time']>400,selections
            js("document.getElementById('view').scrollIntoView({block:'center'});return true;")
            png=command('WebDriver:TakeScreenshot',{'id':None,'full':False,'highlights':[],'scroll':False});(out/'FFD_BODY_FULL_MISSION.png').write_bytes(base64.b64decode(png))
            bodies.append({'page':str(page),'selections':selections,'runtime_production':True})
        elif a.body_cases:
            for page in sorted(a.body_cases.glob('*/phoenix/laboratory.html')):
                command('WebDriver:Navigate',{'url':page.resolve().as_uri()});v=js("const s=document.getElementById('slider');s.value=s.max;s.dispatchEvent(new Event('input'));return {time:window.currentFrameTime,frames:Number(s.max)+1,channels:document.getElementById('layer').options.length,canvas:document.querySelectorAll('canvas').length};")
                assert v['frames']>=4 and abs(v['time']-.09)<1e-8 and v['channels']==49 and v['canvas']>=16,v
                bodies.append({'page':str(page),**v})
            assert len(bodies)==5,bodies
        result={'status':'PASS','scope':'browser rendering and controls; not physical flow validation','source':str(a.page.resolve()),'mission':state,'selections':selections,'controls':controls,'body_laboratories':bodies}
        (out/'FFD_BROWSER_VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));command('WebDriver:DeleteSession')
    finally:
        if sock:sock.close()
        child.terminate()
        try:child.wait(timeout=5)
        except subprocess.TimeoutExpired:child.kill();child.wait()
        log.close()

if __name__=='__main__':main()

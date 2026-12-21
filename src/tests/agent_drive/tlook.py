# what a player sees in a race: python tlook.py id cam secs... -> shots/look_<id>_<cam>_<s>.png (env TOD, VP, DRV)
import sys;from h import *
async def main(b):
    t,cam=sys.argv[1:3];w,h=map(int,os.environ.get('VP','1280x720').split('x'));pg=await b.new_page(viewport={'width':w,'height':h});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'));pg.set_default_timeout(180000)
    await pg.add_init_script("localStorage.setItem('lvf1set',"+json.dumps(json.dumps({'track':t,'gfx':'bal','tod':os.environ.get('TOD','day'),'steer':'touch','assist':'full','voice':False,'eng':False,'cam':cam,'gridN':21,'laps':5,'driver':os.environ.get('DRV','VER')}))+");window.__FREEZE=true")
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_function("()=>__t.state==='play'");last=0
    for s in [float(x) for x in sys.argv[3:]]:
        await pg.evaluate(f"()=>__t.drive({s-last},{{}})");last=s;await pg.evaluate("()=>__t.ev('camInit=false')")
        await pg.evaluate("()=>{window.__FREEZE=false;window.__DRAW=true}");await pg.wait_for_timeout(700);await pg.evaluate("()=>{window.__FREEZE=true}")
        await pg.screenshot(path=R+f'/shots/look_{t}_{cam}_{int(s)}.png')
    print(t,cam,pg.errs[:3]);await pg.close()
run(main)

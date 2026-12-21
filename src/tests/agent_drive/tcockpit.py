# the driver's-eye view: python tcockpit.py id [seconds ...] -> shots/cock_<id>_<s>.png (drives the assisted lap, then draws a few real frames)
import sys;from h import *
async def main(b):
    t=sys.argv[1];pg=await b.new_page(viewport=dict(zip(('width','height'),map(int,os.environ.get('VP','960x540').split('x')))));pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    pg.set_default_timeout(180000);await pg.add_init_script("localStorage.setItem('lvf1set',JSON.stringify({track:'%s',gfx:'bal',steer:'touch',assist:'full',voice:false,eng:false,cam:'cockpit',traffic:'off',driver:'%s',tod:'%s'}));window.__FREEZE=true"%(t,os.environ.get('DRV','VER'),os.environ.get('TOD','day')))
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_function("()=>__t.state==='play'")
    last=0
    for s in [float(x) for x in sys.argv[2:]]:
        await pg.evaluate(f"()=>__t.drive({s-last},{{}})");last=s
        await pg.evaluate("()=>{window.__FREEZE=false;window.__DRAW=true}");await pg.wait_for_timeout(700);await pg.evaluate("()=>{window.__FREEZE=true}")
        await pg.screenshot(path=R+f'/shots/cock_{t}_{int(s)}{os.environ.get("TAG","")}.png')
        print(s,await pg.evaluate("()=>__t.ev(`JSON.stringify({v:Math.round(car.v*3.6),st:+(car.stShow||0).toFixed(2),rig:!!carM.userData.rig,mir:!!MIRRT})`)"))
    print(t,pg.errs[:3]);await pg.close()
run(main)

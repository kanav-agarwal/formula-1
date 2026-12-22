# how a turn looks from behind: python tturn.py id -> shots/turn_<id>.png, a strip of frames through a quick right-left on the keys at 200 km/h
import sys;from h import *
from PIL import Image
async def main(b):
    t=sys.argv[1];pg=await b.new_page(viewport={'width':640,'height':360});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'));pg.set_default_timeout(180000)
    await pg.add_init_script("localStorage.setItem('lvf1set',"+json.dumps(json.dumps({'track':t,'gfx':'bal','tod':'day','steer':'keys','assist':'full','voice':False,'eng':False,'cam':'chase','traffic':'off'}))+");window.__FREEZE=true;window.TSC=1e-6")
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_function("()=>__t.state==='play'")
    await pg.evaluate("()=>{const c=__t.car;c.v=55;c.steer=0;__t.ev('camInit=false;0')}");o=Image.new('RGB',(1920,1080))
    for k in range(9):
        await pg.evaluate("k=>{for(let q=0;q<12;q++){const t=(k*12+q)/60;__t.K.ArrowRight=t>.1&&t<.5;__t.K.ArrowLeft=t>.6&&t<1.25;__t.drive(1/60,{ap:false});__t.ev('sync(1/60,time);0')}}",k)
        await pg.evaluate("()=>{window.__DRAW=true}");await pg.wait_for_timeout(350);await pg.screenshot(path=R+'/shots/_t.png');await pg.evaluate("()=>{window.__DRAW=false}")
        o.paste(Image.open(R+'/shots/_t.png').convert('RGB'),(k%3*640,k//3*360))
    o.save(R+f'/shots/turn_{t}.png');print(t,pg.errs[:3]);await pg.close()
run(main)

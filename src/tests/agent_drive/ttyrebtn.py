# the tyre button (now / next) in a race: python ttyrebtn.py [id] -> shots/tyrebtn_<w>.png; checks its text through wear, a change of next set and a new set, and that the top buttons overlap nothing
import sys;from h import *
T=sys.argv[1] if len(sys.argv)>1 else 'gb-1948'
async def one(b,w,h,touch):
    cx=await b.new_context(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch);pg=await cx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_default_timeout(100000)
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    await pg.add_init_script("localStorage.setItem('lvf1set',"+json.dumps(json.dumps({'track':T,'gfx':'perf','wx':'clear','wx2':1,'form':False,'tod':'day','steer':'touch','assist':'full','voice':False,'eng':False,'gridN':21,'laps':5}))+");window.__FREEZE=true")
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_function("()=>__t.state==='play'");await pg.evaluate("()=>__t.drive(12,{})")
    async def show():
        await pg.evaluate("()=>{window.__FREEZE=false;window.__DRAW=true}");await pg.wait_for_timeout(900);await pg.evaluate("()=>{window.__FREEZE=true}")
        return await pg.evaluate("()=>document.getElementById('tyreBtn').innerText.replace(/\\s+/g,' ')")
    out=[await show()]
    await pg.evaluate("()=>__t.ev('car.wear=.67')");out.append(await show())
    await pg.evaluate("()=>document.getElementById('tyreBtn').click()");out.append(await pg.evaluate("()=>document.getElementById('tyreBtn').innerText.replace(/\\s+/g,' ')"))
    await pg.evaluate("()=>__t.ev('car.wear=.8')");await show();await pg.screenshot(path=R+f'/shots/tyrebtn_{w}.png')
    await pg.evaluate("()=>__t.ev('car.tyre=car.next;car.wear=0')");out.append(await show())
    box=await pg.evaluate("()=>[...document.querySelectorAll('#topBtns button')].map(b=>{const r=b.getBoundingClientRect();return[Math.round(r.left),Math.round(r.right),Math.round(r.height)]})")
    print(w,h,out,box,errs[:2]);await cx.close()
async def main(b):
    await asyncio.gather(one(b,844,390,True),one(b,667,375,True),one(b,1366,768,False))
run(main)

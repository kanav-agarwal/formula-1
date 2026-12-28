# simulated phone: motion permission asked how often, resume countdown, vibration calls per situation, game controller. python thaptic.py [id]
import sys;from h import *
INIT="""window.__asks=0;window.__vib=[];navigator.vibrate=p=>{__vib.push([Math.round(performance.now()),p]);return true};
window.DeviceMotionEvent=class extends Event{};DeviceMotionEvent.requestPermission=async()=>{__asks++;__granted=true;return 'granted'};window.__granted=%s;
setInterval(()=>{if(!__granted)return;const e=new Event('devicemotion');e.accelerationIncludingGravity={x:-9.8,y:.2,z:0};window.dispatchEvent(e)},50);
window.__pad=null;navigator.getGamepads=()=>[__pad];"""
async def main(b):
    t=sys.argv[1] if len(sys.argv)>1 else 'gb-1948'
    for granted in('false','true'):
        c=await b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True);pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.set_default_timeout(90000)
        await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
        await pg.add_init_script("localStorage.setItem('lvf1set',"+json.dumps(json.dumps({'track':t,'gfx':'perf','steer':'tilt','assist':'brake','voice':False,'eng':False,'traffic':'off'}))+");"+INIT%granted)
        await pg.goto('file:///'+R+'/dbg_drive.html');await pg.wait_for_timeout(1500);S=lambda js:pg.evaluate("j=>__t.ev(j)",js)
        async def go():
            await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_function("()=>__t.state==='play'");await pg.wait_for_timeout(3000)
        await go();a=await pg.evaluate("()=>__asks");await S("backToMenu()");await pg.wait_for_timeout(300);await go()
        print('sensor already allowed' if granted=='true' else 'fresh start','-> asked',a,'then',await pg.evaluate("()=>__asks"),'after a second session | tilt works',await S("tilt.got&&!tilt.blocked"),er[:2],flush=True)
        if granted=='true':
            await S("car.v=30;pause()");await pg.wait_for_timeout(300);x=await S("[car.x,car.z].join()");await S("resume()");o=[]
            for k in range(9):
                await pg.wait_for_timeout(450);o.append(await S("state+(state==='count'?Math.ceil(cntT):'')+([car.x,car.z].join()==='%s'?' still':' moving')"%x))
                if k==1:await pg.screenshot(path=R+'/shots/count.png')
            print('countdown:',o);await S("pause();resume();pause()");print('pause during countdown ->',await S("state"));await S("resumeNow()")
            for n,js in(('straight',"car.lk=0;P.gas=0"),('kerb',"putCar(car,turnIdx[2],HWI[turnIdx[2]]-.2,30)"),('grass',"putCar(car,Math.round(N*.02),HWI[Math.round(N*.02)]+2.5,30)"),('lock-up',"putCar(car,Math.round(N*.02),0,40);car.lk=.6;P.brk=1"),('hit',"P.brk=0;putCar(car,Math.round(N*.02),0,40);car.hitT=time")):
                await S("window.TSC=.25;__vib.length=0;"+js);await pg.wait_for_timeout(700);print('  vibration',n,(await pg.evaluate("()=>__vib.map(v=>v[1])"))[:9])
            await pg.evaluate("()=>{const B=Array.from({length:17},()=>({value:0,pressed:false}));window.__rum=[];__pad={connected:true,mapping:'standard',axes:[.6,0,0,0],buttons:B,vibrationActuator:{playEffect:(k,o)=>{__rum.push([o.duration,+o.strongMagnitude.toFixed(2),+o.weakMagnitude.toFixed(2)]);return Promise.resolve()}}};B[7].value=.7;B[7].pressed=true}")
            await S("window.TSC=1;putCar(car,Math.round(N*.02),0,20)");await pg.wait_for_timeout(700);print('controller: gas',await S("thrK"),'steer',await S("(car.stShow||0).toFixed(2)"),'rumble',(await pg.evaluate("()=>__rum"))[:3]);print(er[:2])
        await c.close()
run(main)

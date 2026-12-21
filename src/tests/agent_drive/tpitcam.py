# pictures of the pit road and pit building: python tpitcam.py id q[:cam] ...  q: path sample or mid; cam: wide (the building from across the track), chase (behind a car placed on the path, default), high (from above and behind), top (straight down)
import sys,base64;from h import *
async def main(b):
    t=sys.argv[1];pg=await b.new_page(viewport={'width':960,'height':540});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    pg.set_default_timeout(180000);await pg.add_init_script("localStorage.setItem('lvf1set',JSON.stringify({track:'%s',gfx:'bal',tod:'day',steer:'touch',assist:'full',voice:false,eng:false,form:false,gridN:3,laps:5}));window.__FREEZE=true;window.__DRAW=true"%t)
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_timeout(2500)
    for a in sys.argv[2:]:
        q,cam=(a.split(':')+['chase'])[:2]
        u=await pg.evaluate("""([q,cam])=>__t.ev(`(()=>{const q=(${JSON.stringify(q)}==='mid'?Math.round((PIT.rA+PIT.rB)/2):+${JSON.stringify(q)}),cam='${cam}';const [x,z]=qAt(q,0),h=QH[q],y=QV[q];car.x=x;car.z=z;car.h=h;car.pit='out';car.q=q;car.py=y;car.v=0;carM.position.set(x,y,z);carM.rotation.set(0,-h,pyPitch(car),'YXZ');
             const C=camera;C.fov=cam==='top'?50:62;C.aspect=960/540;C.updateProjectionMatrix();const f=[Math.cos(h),Math.sin(h)];if(cam==='wide'){const a=qAt(q,-55),b=qAt(q,14);C.position.set(a[0],14,a[1]);C.lookAt(b[0],7,b[1])}else if(cam==='top'){C.up.set(Math.cos(h),0,Math.sin(h));C.position.set(x,120,z);C.lookAt(x,0,z)}else if(cam==='high'){C.position.set(x-f[0]*28,y+16,z-f[1]*28);C.lookAt(x+f[0]*20,y,z+f[1]*20)}else{C.position.set(x-f[0]*8,y+2.4,z-f[1]*8);C.lookAt(x+f[0]*12,y+1.1,z+f[1]*12)}
             scene.updateMatrixWorld(true);R3.setRenderTarget(null);R3.setSize(960,540);hzCam(1);R3.render(scene,C);hzCam(0);return R3.domElement.toDataURL('image/png')})()`)""",[q,cam])
        open(R+f'/shots/pitcam_{t}_{q}_{cam}.png','wb').write(base64.b64decode(u.split(',')[1]))
    print(t,pg.errs[:2]);await pg.close()
run(main)

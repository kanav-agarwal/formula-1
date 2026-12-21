# pictures of the hills: python thill.py id spec ...  spec = T<turn>[+-metres]:<cam>  cam: chase (behind, low), high (behind, above), side (from the left, wide), front (looking back at the car)
import sys,base64,re;from h import *
async def main(b):
    t=sys.argv[1];pg=await b.new_page(viewport={'width':960,'height':540});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    pg.set_default_timeout(180000);await pg.add_init_script("localStorage.setItem('lvf1set',JSON.stringify({track:'%s',gfx:'bal',tod:'day',steer:'touch',assist:'full',voice:false,eng:false,form:false,gridN:3,laps:5}));window.__FREEZE=true;window.__DRAW=true"%t)
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_timeout(2500)
    for a in sys.argv[2:]:
        sp,cam=(a.split(':')+['chase'])[:2];m=re.match(r'T(\d+)([+-]\d+)?',sp);tn,off=int(m.group(1)),int(m.group(2) or 0)
        u=await pg.evaluate("""([tn,off,cam])=>__t.ev(`(()=>{const i=((turnIdx[${tn}]+Math.round(${off}/DS))%N+N)%N,x=PX[i],z=PZ[i],h=HD[i];car.x=x;car.z=z;car.h=h;car.idx=i;car.v=0;carM.position.set(x,0,z);carM.rotation.set(0,-h,0,'YXZ');
             const C=camera,f=[Math.cos(h),Math.sin(h)],r=[-f[1],f[0]],cm='${cam}';C.fov=cm==='side'?50:62;C.aspect=960/540;C.updateProjectionMatrix();
             if(cm==='high'){C.position.set(x-f[0]*34,18,z-f[1]*34);C.lookAt(x+f[0]*30,0,z+f[1]*30)}else if(cm==='side'){C.position.set(x-r[0]*110-f[0]*20,14,z-r[1]*110-f[1]*20);C.lookAt(x+f[0]*10,0,z+f[1]*10)}else if(cm==='front'){C.position.set(x+f[0]*30,4,z+f[1]*30);C.lookAt(x,1,z)}else{C.position.set(x-f[0]*9,2.6,z-f[1]*9);C.lookAt(x+f[0]*14,1.2,z+f[1]*14)}
             scene.updateMatrixWorld(true);R3.setRenderTarget(null);R3.setSize(960,540);hzCam(1);R3.render(scene,C);hzCam(0);return R3.domElement.toDataURL('image/png')})()`)""",[tn,off,cam])
        open(R+f'/shots/hill_{t}_{sp}_{cam}.png','wb').write(base64.b64decode(u.split(',')[1]))
    print(t,pg.errs[:2]);await pg.close()
run(main)

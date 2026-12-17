# the pit lane from above, with cars running: python tpitview.py ids out_prefix [height] [metres from the line]
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await b.new_page(viewport={'width':900,'height':620});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
        await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
        pg.set_default_timeout(120000);await pg.goto('file:///'+R+'/dbg_drive.html');await pg.evaluate("s=>localStorage.setItem('lvf1set',JSON.stringify(s))",{'track':t,'gfx':'perf','tod':'day','steer':'touch','assist':'full','voice':False,'eng':False,'form':False,'gridN':3,'laps':5})
        await pg.reload();await pg.wait_for_timeout(1500);await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_timeout(1500)
        H=float(sys.argv[3]) if len(sys.argv)>3 else 0;M=float(sys.argv[4]) if len(sys.argv)>4 else 1e9
        u=await pg.evaluate("""([H,M])=>{window.__FREEZE=true;return __t.ev(`(()=>{const L=pOff(PX2);let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let o=0;o<=L;o+=3){const i=(PE0+o)%N;x0=Math.min(x0,PX[i]);x1=Math.max(x1,PX[i]);z0=Math.min(z0,PZ[i]);z1=Math.max(z1,PZ[i])}
          let cx=(x0+x1)/2,cz=(z0+z1)/2,h=Math.max((z1-z0)/.8,(x1-x0)/1.2)*.95+60;const M=${M},H=${H};if(M<1e8){const i=(Math.round(M/DS)+N)%N;cx=PX[i];cz=PZ[i]}if(H)h=H;scene.fog=null;const cam=new THREE.PerspectiveCamera(55,900/620,1,9000);cam.up.set(0,0,-1);cam.position.set(cx,h,cz);cam.lookAt(cx,0,cz);
          R3.setRenderTarget(null);R3.setSize(900,620);R3.render(scene,cam);return R3.domElement.toDataURL('image/png')})()`)}""",[H,M])
        import base64;open(sys.argv[2]+t+'.png','wb').write(base64.b64decode(u.split(',')[1]));print(t,pg.errs[:2]);await pg.close()
run(main)

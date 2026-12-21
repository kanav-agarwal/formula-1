# pictures of every team's car: python tcars.py [id] [shape] -> shots/cars_sheet.png (each team from the front left and the rear right; 'shape': from the side and low at the front, for body shapes)
import sys,base64,io;from h import *
from PIL import Image
TEAMS=['MER','FER','MCL','RBR','RB','ALP','WIL','AST','HAA','AUD','CAD']
async def main(b):
    t=sys.argv[1] if len(sys.argv)>1 else 'gb-1948';pg=await b.new_page(viewport={'width':640,'height':360});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    pg.set_default_timeout(180000);await pg.add_init_script("localStorage.setItem('lvf1set',JSON.stringify({track:'%s',gfx:'bal',tod:'day',steer:'touch',assist:'full',voice:false,eng:false,form:false,gridN:3,laps:5}));window.__FREEZE=true;window.__DRAW=true"%t)
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_timeout(2500)
    sheet=Image.new('RGB',(640*4,360*6),'white')
    for k,tm in enumerate(TEAMS):
        for v,(ang,dist,hgt) in enumerate([(1.5708,5.6,.75),(.42,7.5,1.05)] if 'shape' in sys.argv else [(2.4,6.2,1.6),(-0.7,6.2,1.8)]):
            u=await pg.evaluate("""([tm,ang,dist,hgt])=>__t.ev(`(()=>{const i=Math.round(N*.5),x=PX[i],z=PZ[i],h=HD[i];if(!window.__CM)window.__CM={};const g=__CM['${tm}']=__CM['${tm}']||makeCar('${tm}',false,7);for(const k in __CM)__CM[k].visible=k==='${tm}';carM.visible=false;for(const c of ai)c.m.visible=false;
              g.position.set(x,0,z);g.rotation.set(0,-h,0);const a=h+${ang},C=camera;C.fov=40;C.aspect=640/360;C.updateProjectionMatrix();C.position.set(x+Math.cos(a)*${dist},${hgt},z+Math.sin(a)*${dist});C.lookAt(x,.45,z);
              scene.updateMatrixWorld(true);R3.setRenderTarget(null);R3.setSize(640,360);hzCam(1);R3.render(scene,C);hzCam(0);return R3.domElement.toDataURL('image/png')})()`)""",[tm,ang,dist,hgt])
            im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])));sheet.paste(im,((k%2)*1280+v*640,(k//2)*360))
    sheet.save(R+'/shots/'+('shape_sheet' if 'shape' in sys.argv else 'cars_sheet')+'.png');print('ok',pg.errs[:2]);await pg.close()
run(main)

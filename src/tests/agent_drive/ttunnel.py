# the chase, T-cam and cockpit cameras through Abu Dhabi's pit exit tunnel: python ttunnel.py [cam] -> shots/tunnel_<cam>.png, and how far the camera is above the road under it
import sys,io;from h import *;import h
from PIL import Image
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
async def main(b):
    cam=sys.argv[1] if len(sys.argv)>1 else 'chase';pg=await load(b,'ae-2009','race',{'gridN':2,'laps':10,'form':False,'vsc':False,'fails':False,'slot':'pole','assist':'full','pitdrv':'self','gfx':'bal','cam':cam,'tod':'day'})
    await pg.set_viewport_size({'width':844,'height':390});await pg.evaluate("()=>__t.drive(1)")
    r=await pg.evaluate("()=>__t.ev('JSON.stringify([PIT.TC,QN,DS,PIT.XM])')");ta,tb=json.loads(r)[0];QN,DS=json.loads(r)[1:3];fr=[]
    at=[ta-60/DS,ta-35/DS,ta-12/DS,(ta+tb)/2,tb+8/DS,tb+30/DS,tb+55/DS,tb+75/DS,QN-6]
    for q in at:
        q=int(min(q,QN-6))
        o=await pg.evaluate("""q=>__t.ev(`(()=>{raceState='race';ai.forEach(c=>{const i=(PE0+(N>>1))%N;putCar(c,i,0,0)});const i=QI[${q}];putCar(car,i,0,15);car.pit='out';car.q=${q};car.ql=0;car.x=QX[${q}];car.z=QZ[${q}];car.h=QH[${q}];car.py=QV[${q}];car.idx=i;car.prev=i;car.lap=1;car.v=15;camInit=false;if(!window.__hk){window.__hk=1;const d=hud;hud=function(){window.__cam=[camera.position.y,car.py,car.pit,car.q];return d()}}})()`)""",q)
        await pg.evaluate("()=>{window.__FREEZE=false;window.__DRAW=true}");await pg.wait_for_timeout(350);await pg.evaluate("()=>{window.__FREEZE=true}")
        im=await pg.screenshot(path=R+f'/shots/tunnel_{cam}_{len(fr)}.png');fr.append(Image.open(io.BytesIO(im)).convert('RGB'))
        print(q,await pg.evaluate("()=>JSON.stringify(window.__cam)"),flush=True);await pg.evaluate("()=>{window.__DRAW=false}")
    M=Image.new('RGB',(1920,9//3*296))
    for k,f in enumerate(fr):M.paste(f.resize((640,296)),(k%3*640,k//3*296))
    M.save(R+f'/shots/tunnel_{cam}.png');print(pg.errs[:2])
run(main)

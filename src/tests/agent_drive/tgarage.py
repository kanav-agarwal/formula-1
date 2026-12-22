# the inside of the garages: python tgarage.py id[,id] [day|night|real] [team index or -1 = player's] [gfx] -> shots/garage_<id>.png: from the lane, from the driver's eyes in the box, inside looking back, along the lane. Prints gap to the next box, garage size and triangles.
import sys,base64,io;from h import *;import h
from PIL import Image
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
A=sys.argv+['']*4
async def main(b):
    for t in (__import__("tids").ALL if A[1]=="all" else A[1].split(",")) if 1 else A[1].split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':10,'form':False,'gfx':A[4] or 'bal','tod':A[2] or 'day'});await pg.evaluate("()=>{__t.drive(.2);__t.ev('applyTOD()')}")
        M=Image.new('RGB',(1920,1080))
        for k,(x,y,z,tx,ty,tz) in enumerate([(-7,1.75,-3.4,1,1.5,6),(.3,.95,0,5,1.3,6),(3.2,1.8,8.6,-2,1.2,0),(-16,2.6,-3.6,8,1.8,3)]):
            u=await pg.evaluate("""([n,x,y,z,tx,ty,tz])=>__t.ev(`(()=>{const bx=${n}<0?car.boxAt:QB[${n}%QB.length],[X,Z]=qAt(bx,BOXO),h=QH[bx],w=(a,b,c)=>[X+Math.cos(h)*a-Math.sin(h)*c*PS,b,Z+Math.sin(h)*a+Math.cos(h)*c*PS];
              const G=window.__GAR&&__GAR.find(g=>g.bx===bx),dep=G?G.D:3,zz=Math.min(${z},2.6+dep-.5),C=camera;C.fov=62;C.aspect=16/9;C.near=.1;C.updateProjectionMatrix();carM.visible=false;const p=w(${x},${y},zz),q=w(${tx},${ty},${tz});C.position.set(...p);C.lookAt(...q);window.garTick&&garTick(1);try{garTick(1)}catch(e){}
              R3.setRenderTarget(null);R3.setSize(960,540);scene.updateMatrixWorld(true);hzCam(1);R3.render(scene,C);hzCam(0);return R3.domElement.toDataURL('image/png')})()`)""",[int(A[3] or -1),x,y,z,tx,ty,tz])
            M.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'),((k%2)*960,(k//2)*540))
        M.save(f'{R}/shots/garage_{t}.png');print(t,await pg.evaluate("()=>JSON.stringify((window.__GAR||[]).map(g=>[g.bx,+g.W.toFixed(1),+g.D.toFixed(1),g.tri]))"),pg.errs[:3],flush=True);await pg.close()
run(main)

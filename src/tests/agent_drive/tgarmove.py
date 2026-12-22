# the garage staff move: two pictures 0.9 s apart, amplified difference. python tgarmove.py id -> shots/garmove.png
import sys,base64,io;from h import *;import h
from PIL import Image,ImageChops
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
async def main(b):
    pg=await load(b,sys.argv[1],'race',{'gridN':21,'laps':10,'form':False,'gfx':'bal','tod':'day'});await pg.evaluate("()=>{__t.drive(.2);__t.ev('applyTOD()')}");I=[]
    for g in(3.0,3.9,9.5):
        u=await pg.evaluate("""g=>__t.ev(`(()=>{const bx=car.boxAt,[X,Z]=qAt(bx,BOXO),h=QH[bx],w=(a,b,c)=>[X+Math.cos(h)*a-Math.sin(h)*c*PS,b,Z+Math.sin(h)*a+Math.cos(h)*c*PS],C=camera;C.fov=50;C.aspect=16/9;C.near=.1;C.updateProjectionMatrix();C.position.set(...w(-2.5,1.8,3.2));C.lookAt(...w(1.5,1.1,9));for(let k=0;k<14;k++)garTick(1);GART.value=${g};R3.setRenderTarget(null);R3.setSize(960,540);scene.updateMatrixWorld(true);hzCam(1);R3.render(scene,C);hzCam(0);return R3.domElement.toDataURL('image/png')})()`)""",g);I.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'))
    M=Image.new('RGB',(1920,1080))
    for k,i in enumerate(I+[ImageChops.difference(I[0],I[1]).point(lambda v:min(255,v*3))]):M.paste(i,((k%2)*960,(k//2)*540))
    M.save(R+'/shots/garmove.png');print(pg.errs[:3])
run(main)

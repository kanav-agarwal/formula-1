# pictures of the pit building from the air and from the straight, on the graphics chip: python tpitbuild.py ids|all [name]   -> shots/pitbuild_<name>.png (two pictures per circuit)
import sys,io,base64;from h import *;import h
from tids import ALL
from PIL import Image,ImageDraw
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
async def main(b):
    ids=(ALL if sys.argv[1]=='all' else sys.argv[1]).split(',');F=[]
    for t in ids:
        pg=await load(b,t,'race',{'gfx':'bal','tod':'day','gridN':3,'form':False});await pg.evaluate("()=>__t.ev('applyTOD()')")
        for cam in ('air','road'):
            u=await pg.evaluate("""cam=>__t.ev(`(()=>{const m=(PIT.rA+PIT.rB)>>1,C=camera,h=QH[m],c=qAt(m,0),f=[Math.cos(h),Math.sin(h)],o=[-Math.sin(h)*PS,Math.cos(h)*PS];C.near=.3;C.fov=60;C.aspect=16/9;C.updateProjectionMatrix();const L=(PBR[1]-PBR[0])*DS;carM.visible=false;
              if('${cam}'==='air'){C.position.set(c[0]-o[0]*L*.42-f[0]*L*.42,L*.26,c[1]-o[1]*L*.42-f[1]*L*.42);C.lookAt(c[0]+o[0]*10,4,c[1]+o[1]*10)}else{const i=(QI[PBR[0]]-Math.round(60/DS)+N)%N;C.position.set(PX[i],2.2,PZ[i]);C.lookAt(PX[(i+60)%N]+o[0]*10,9,PZ[(i+60)%N]+o[1]*10)}
              todTick();scene.updateMatrixWorld(true);R3.setRenderTarget(null);R3.setSize(960,540);hzCam(1);R3.render(scene,C);hzCam(0);return R3.domElement.toDataURL('image/png')})()`)""",cam);im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').resize((640,360));ImageDraw.Draw(im).text((8,8),t,fill=(255,255,0));F.append(im)
        print(t,pg.errs[:2] or 'ok',flush=True);await pg.close()
    M=Image.new('RGB',(1280 if len(F)<5 else 1920,360*((len(F)+(1 if len(F)<5 else 2))//(2 if len(F)<5 else 3))));c=M.width//640
    for k,f in enumerate(F):M.paste(f,(k%c*640,k//c*360))
    M.save(R+'/shots/pitbuild_%s.png'%(sys.argv[2] if len(sys.argv)>2 else 'x'))
run(main)

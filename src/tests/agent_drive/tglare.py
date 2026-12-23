# sun glare, mirage, haze and water: python tglare.py id metres[,metres] [tod] [cam] [yaw degrees: turn the car] -> shots/glare_<id>.png; 'sun' instead of metres = the places where you drive into the sun
import sys,io;from h import *;import h
from PIL import Image
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
A=sys.argv+['']*5
async def main(b):
    t=A[1];pg=await load(b,t,'practice',{'gfx':'bal','cam':A[4] or 'chase','traffic':'off','form':False,'tod':A[3] or 'sunset'});await pg.set_viewport_size({'width':960,'height':540});await pg.evaluate("()=>__t.ev('applyTOD()')")
    if A[2]=='sun':at=await pg.evaluate("()=>__t.ev('(()=>{const a=Math.atan2(SUN.z,SUN.x),o=[];for(let i=0;i<N;i++)o.push([Math.abs(angDiff(HD[i],a)),i*DS]);o.sort((x,y)=>x[0]-y[0]);const r=[];for(const [d,m] of o){if(r.every(q=>Math.abs(q-m)>150))r.push(m);if(r.length>3)break}return r})()')")
    else:at=[float(x) for x in A[2].split(',')]
    fr=[]
    for m in at[:4]:
        await pg.evaluate("([m,y])=>{window.__DRAW=true;__t.ev(`{const i=Math.round(${m}/DS+N)%N;putCar(car,i,0,20);car.prev=i;car.h+=${y}};camInit=false`)}",[m,float(A[5] or 0)/57.3]);await pg.wait_for_timeout(500);await pg.evaluate("()=>__t.ev('camInit=false')");await pg.wait_for_timeout(250);fr.append(Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'));await pg.evaluate("()=>{window.__DRAW=false}")
    M=Image.new('RGB',(1920,540*((len(fr)+1)//2)));[M.paste(f,((k%2)*960,(k//2)*540)) for k,f in enumerate(fr)];M.save(R+'/shots/glare_%s.png'%t);print(t,at,pg.errs[:3])
run(main)

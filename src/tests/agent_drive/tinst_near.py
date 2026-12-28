# close views: near.py name id:metres:side:kind[:tod] ... kind g=grass at the verge, s=nearest crowd tile, f=standing fans
import sys,io;from h import *;import h
from PIL import Image,ImageDraw
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
async def one(b,q):
    t,m,s,k,tod=(q.split(':')+['day'])[:5]
    pg=await load(b,t,'practice',{'gfx':'ultra','traffic':'off','form':False,'tod':tod});await pg.set_viewport_size({'width':960,'height':540});log=[];pg.on('console',lambda c:log.append(c.text[:300]) if c.type in('error','warning') else None)
    await pg.add_style_tag(content='body *{visibility:hidden !important} canvas#c,canvas:first-of-type{visibility:visible !important}')
    r=await pg.evaluate("([m,s,k])=>{window.__DRAW=true;return __t.ev(`(()=>{const i=Math.round(${m}/DS+N)%N,s=${s},k='${k}';putCar(car,i,0,0);car.prev=i;const o=HWI[i]+(k==='g'?1:0),x=PX[i]-Math.sin(HD[i])*s*o,z=PZ[i]+Math.cos(HD[i])*s*o;let tx=x+Math.cos(HD[i])*8-Math.sin(HD[i])*s*4,tz=z+Math.sin(HD[i])*8+Math.cos(HD[i])*s*4,ty=.1;let cx=x,cz=z,cy=k==='g'?.9:3;if(k!=='g'){let bd=1e9,B=null;for(const t of INST.PT.values()){if((k==='f'?1:0)!==(t.rows[0][9]||0))continue;const d=Math.hypot(t.x-x,t.z-z);if(d<bd){bd=d;B=t}}const q=B.rows[B.rows.length>>1];cx=B.x+q[5]*(k==='f'?9:16);cz=B.z+q[6]*(k==='f'?9:16);tx=B.x;tz=B.z;ty=q[4]+1;cy=q[4]+2}window.CAMFIX=[cx,cy,cz,tx,ty,tz];return JSON.stringify([INST.stat,INST.level(),INST.PT.size,SROW.length])})()`)}",[float(m),int(s),k])
    await pg.wait_for_timeout(2500);r2=await pg.evaluate("()=>__t.ev(`(()=>{let p=0,g=0;for(const t of INST.PT.values())if(t.m&&t.m.geometry)p+=t.m.geometry.instanceCount;for(const t of INST.GT)if(t.m&&t.m.geometry)g+=t.m.geometry.instanceCount;return JSON.stringify([p,g])})()`)")
    print(q,r,r2,pg.errs[:2],[x for x in log if 'stall' not in x and 'ERR_' not in x and 'CORS' not in x][:2],flush=True)
    im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB');ImageDraw.Draw(im).text((8,6),q,fill=(255,255,0));await pg.close();return im
async def main(b):
    S=sys.argv[2:];F=[]
    for k in range(0,len(S),3):F+=await asyncio.gather(*[one(b,q) for q in S[k:k+3]])
    M=Image.new('RGB',(960*min(2,len(F)),540*((len(F)+1)//2)))
    for k,f in enumerate(F):M.paste(f,((k%2)*960,(k//2)*540))
    M.save(f'{R}/shots/near_{sys.argv[1]}.jpg',quality=88)
run(main)

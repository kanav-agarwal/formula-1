# Corner barriers and marshal posts close up: tbarrier.py ids [gfx] [tod] -> shots/barrier_<id>.png
import sys,os,asyncio
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
from PIL import Image
G=sys.argv[2] if len(sys.argv)>2 else 'bal';TOD=sys.argv[3] if len(sys.argv)>3 else 'day'
PICK="""(()=>{const T=turnIdx.filter(i=>VL[i]<46).sort((a,b)=>VL[a]-VL[b]).filter((_,k,A)=>k===0||k===A.length-1),o=[];const at=(i,s,d)=>[PX[i]-Math.sin(HD[i])*s*d,PZ[i]+Math.cos(HD[i])*s*d];
 for(const i of T){const a=(i-6+N)%N,b=(i+6)%N,mx=(PX[a]+PX[b])/2-PX[i],mz=(PZ[a]+PZ[b])/2-PZ[i],s=-Math.sign(mx*-Math.sin(HD[i])+mz*Math.cos(HD[i]))||1,j=(i+6)%N,k=(i-12+N)%N,w=s>0?WR_[j]:WL_[j],c=at(k,s,Math.max(2,w-9)),q=at(j,s,w+.4);o.push([i,[c[0],1.5,c[1],q[0],.9,q[1]]])}
 for(const m of [MPOST[1],MPOST[Math.floor(MPOST.length/2)]].filter(Boolean)){const [i,s,w]=m,k=(i-5+N)%N,c=at(k,s,Math.max(1,w-6)),q=at(i,s,w+2);o.push([i,[c[0],1.6,c[1],q[0],1.6,q[1]]])}return o})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for T in sys.argv[1].split(','):
            pg=await newpage(b,960,540);await setup(pg,800,track=T,gfx=G,tod=TOD,traffic='off',sound=False);await start(pg,'practice');ims=[]
            S=await pg.evaluate("c=>window.__ev(c)",PICK);await pg.evaluate("()=>{const c=window.__ev('R3.domElement');for(let e=c;e&&e!==document.body;e=e.parentElement)for(const k of e.parentElement.children)if(k!==e&&k.tagName!=='SCRIPT')k.style.setProperty('display','none','important')}")
            for s in S:
                for cam in (s[1],):
                    await pg.evaluate(f"window.__ev(`putCar(car,{s[0]},0,0);window.CAMFIX={cam}`)")
                    f=await pg.evaluate("()=>new Promise(r=>{let n=0;const k=()=>++n>4?r(n):requestAnimationFrame(k);k()})")
                    o=f'{R}/shots/_ba_{T}.png';await pg.screenshot(path=o);ims.append(Image.open(o).convert('RGB'));os.remove(o)
            I=Image.new('RGB',(1920,540*max(1,(len(ims)+1)//2)));[I.paste(i,((k%2)*960,(k//2)*540)) for k,i in enumerate(ims)];I.save(f'{R}/shots/barrier_{T}.png')
            print(T,await pg.evaluate("()=>window.__ev('JSON.stringify(R3.info.render)')"),[e for e in pg.errs if 'GPU stall' not in e][:4],flush=True);await pg.close()
        await b.close()
asyncio.run(main())

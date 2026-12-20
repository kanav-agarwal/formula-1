# Trees close up and from a distance: ttrees.py ids [gfx] [tod] -> shots/trees_<id>.png. Picks spots on the lap with the most trees beside the track.
import sys,os,asyncio
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
from PIL import Image
G=sys.argv[2] if len(sys.argv)>2 else 'bal';TOD=sys.argv[3] if len(sys.argv)>3 else 'day'
PICK="""(()=>{const T=ENVTREES||[],o=[];for(let i=0;i<N;i+=40){let n=0;for(const t of T){const d=Math.hypot(t[0]-PX[i],t[1]-PZ[i]);if(d<60)n++}o.push([n,i])}o.sort((a,b)=>b[0]-a[0]);const g=[];for(const [n,i] of o)if(g.every(k=>Math.min(Math.abs(k[1]-i),N-Math.abs(k[1]-i))>N/8)){g.push([n,i]);if(g.length>2)break}
 return g.map(([n,i])=>{let b=null;for(const t of T){const d=Math.hypot(t[0]-PX[i],t[1]-PZ[i]);if(d<70&&(!b||d<b[0]))b=[d,t[0],t[1]]}return{n,i,x:PX[i],z:PZ[i],h:HD[i],t:b}})})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for T in sys.argv[1].split(','):
            pg=await newpage(b,960,540);await setup(pg,800,track=T,gfx=G,tod=TOD,traffic='off',sound=False);await start(pg,'practice');ims=[]
            S=await pg.evaluate("c=>window.__ev(c)",PICK);await pg.evaluate("()=>{const c=window.__ev('R3.domElement');for(let e=c;e&&e!==document.body;e=e.parentElement)for(const k of e.parentElement.children)if(k!==e&&k.tagName!=='SCRIPT')k.style.setProperty('display','none','important')}")
            for s in S:
                import math
                c,sn=math.cos(s['h']),math.sin(s['h']);x,z=s['x'],s['z'];tx,tz=(s['t'][1],s['t'][2]) if s['t'] else (x+c*20,z+sn*20)
                d=math.hypot(tx-x,tz-z) or 1;k=max(.0,1-13/d)
                for cam in ([x,1.6,z,x+c*40,4,z+sn*40],[x+(tx-x)*k,2.2,z+(tz-z)*k,tx,5,tz]):
                    await pg.evaluate(f"window.__ev(`putCar(car,{s['i']},0,0);window.CAMFIX={cam}`)")
                    f=await pg.evaluate("()=>new Promise(r=>{let n=0;const k=()=>++n>4?r(n):requestAnimationFrame(k);k()})")
                    o=f'{R}/shots/_tr_{T}.png';await pg.screenshot(path=o);ims.append(Image.open(o).convert('RGB'));os.remove(o)
            I=Image.new('RGB',(1920,540*max(1,(len(ims)+1)//2)));[I.paste(i,((k%2)*960,(k//2)*540)) for k,i in enumerate(ims)];I.save(f'{R}/shots/trees_{T}.png')
            print(T,await pg.evaluate("()=>window.__TREES"),[s['n'] for s in S],await pg.evaluate("()=>window.__ev('JSON.stringify(R3.info.render)')"),[e for e in pg.errs if 'GPU stall' not in e][:4],flush=True);await pg.close()
        await b.close()
asyncio.run(main())

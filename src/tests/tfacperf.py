# Cost of the building walls: median frame time with the real wall materials against plain textured ones, same view, taking turns: tfacperf.py id gfx metres[,metres]
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
A=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-frame-rate-limit','--disable-gpu-vsync']
async def main():
    async with async_playwright() as p:
        T,G,M=sys.argv[1],sys.argv[2],[float(x) for x in sys.argv[3].split(',')]
        b=await p.chromium.launch(args=A,channel='chromium');pg=await newpage(b,1280,720,page='dbg_ui.html');await setup(pg,1500,track=T,gfx=G,tod='day',traffic='off',sound=False);await start(pg,'practice')
        await pg.evaluate("""()=>{__ev(`window.L=[];scene.traverse(m=>{if(m.isMesh&&m.material.userData&&m.material.userData.fac){const a=m.material,o=new THREE.MeshStandardMaterial({map:a.map,emissive:0xffffff,emissiveMap:a.map,emissiveIntensity:0,roughness:.88,vertexColors:true,side:THREE.DoubleSide});o.defines=Object.assign({},a.defines);pbrFrom(o,1.5,.1,.9,.25,.6);L.push([m,a,o])}})`)}""")
        for m in M:
            await pg.evaluate(f"()=>__ev(`putCar(car,Math.round({m}/DS),0,0);camInit=false`)");R={0:[],1:[]}
            await pg.wait_for_timeout(800)
            o=await pg.evaluate("""async()=>{const f=(k,ms)=>new Promise(r=>{L.forEach(q=>q[0].material=q[1+k]);let n=-4,t=0;const g=()=>{n++;if(n===0)t=performance.now();if(n>0&&performance.now()-t>ms){r((performance.now()-t)/n)}else requestAnimationFrame(g)};requestAnimationFrame(g)});
              await f(0,400);await f(1,400);const q=[],A=[],B=[];for(let i=0;i<24;i++){let a,b;if(i%2){a=await f(0,250);b=await f(1,250)}else{b=await f(1,250);a=await f(0,250)}q.push(a/b);A.push(a);B.push(b)}const m=x=>x.slice().sort((a,b)=>a-b)[x.length>>1];return{ratioTime:+m(q).toFixed(3),newMs:+m(A).toFixed(2),oldMs:+m(B).toFixed(2),minNew:+Math.min(...A).toFixed(2),minOld:+Math.min(...B).toFixed(2)}}""")
            print(T,G,m,o,flush=True)
        await b.close()
asyncio.run(main())

# draw calls and triangles per frame at a few places: calls.py id:m[:cam:tod],... [gfx] [dens]
import sys;from h import *;import h
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
S=sys.argv[1].split(',');G=sys.argv[2] if len(sys.argv)>2 else 'ultra';D=sys.argv[3] if len(sys.argv)>3 else None
async def one(b,q):
    t,m,cam,tod=(q.split(':')+['chase','day'])[:4] if len(q.split(':'))<4 else q.split(':')
    x={'gfx':G,'cam':cam,'traffic':'off','form':False,'tod':tod}
    if D:x['dens']=D
    pg=await load(b,t,'practice',x);await pg.set_viewport_size({'width':960,'height':540})
    await pg.evaluate("m=>{window.__DRAW=true;__t.ev(`{const i=Math.round(${m}/DS+N)%N;putCar(car,i,0,20);car.prev=i};camInit=false`)}",float(m));await pg.wait_for_timeout(2000)
    r=await pg.evaluate("""async()=>{const R=__t.ev('R3'),o=[];R.info.autoReset=false;for(let k=0;k<6;k++){R.info.reset();await new Promise(f=>requestAnimationFrame(()=>requestAnimationFrame(f)));o.push([R.info.render.calls/1|0,R.info.render.triangles])}
      const V={};__t.scene.traverseVisible(q=>{if(!q.isMesh)return;let p=q,n='';while(p&&p.parent!==__t.scene){p=p.parent}n=(p.isGroup||p.children.length?'group:'+p.children.length:q.isInstancedMesh?'inst':'mesh');V[n]=(V[n]||0)+1});const e=await new Promise(f=>{const L=[];let l=performance.now(),k=0;const g=()=>{const n=performance.now();L.push(n-l);l=n;++k<60?requestAnimationFrame(g):f(L.sort((a,b)=>a-b)[30])};g()});
      return[o.slice(-2),Object.entries(V).sort((a,b)=>b[1]-a[1]).slice(0,12),e]}""")
    print(q,G,D,json.dumps(r),pg.errs[:2],flush=True);await pg.close()
async def main(b):
    for k in range(0,len(S),3):await asyncio.gather(*[one(b,q) for q in S[k:k+3]])
run(main)

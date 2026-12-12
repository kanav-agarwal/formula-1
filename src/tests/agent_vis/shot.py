# python shot.py id:tod:gfx[,..] [prefix]  -> shots/<prefix><id>_<tod>_<gfx>_<view>.png
import asyncio,sys,os
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');R=os.path.dirname(os.path.dirname(H))
PRE=sys.argv[2] if len(sys.argv)>2 else ''
VIEWS="""()=>{const T=__t,n=T.N;let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let i=0;i<n;i++){x0=Math.min(x0,T.PX[i]);x1=Math.max(x1,T.PX[i]);z0=Math.min(z0,T.PZ[i]);z1=Math.max(z1,T.PZ[i])}
 const cx=(x0+x1)/2,cz=(z0+z1)/2,R=Math.max(x1-x0,z1-z0);const v={ov:[cx,R*1.05,cz+R*.35,cx,0,cz]};
 [.45].forEach((f,k)=>{const i=Math.floor(n*f),h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h);v['ob'+k]=[T.PX[i]-fx*120,70,T.PZ[i]-fz*120,T.PX[i]+fx*200,0,T.PZ[i]+fz*200]});
 [.03,.6].forEach((f,k)=>{const i=Math.floor(n*f),h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h);v['gr'+k]=[T.PX[i]-fx*6,2.2,T.PZ[i]-fz*6,T.PX[i]+fx*120,1.2,T.PZ[i]+fz*120]});
 {const i=(T.N-60)%n,h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h),rx=-fz,rz=fx,s=T.PS;v.pit=[T.PX[i]-rx*s*25-fx*60,32,T.PZ[i]-rz*s*25-fz*60,T.PX[i]+rx*s*20+fx*40,3,T.PZ[i]+rz*s*20+fz*40]}
 return v}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for spec in sys.argv[1].split(','):
            t,tod,gfx=spec.split(':')
            pg=await b.new_page(viewport={'width':960,'height':540});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+H+'/'+os.environ.get('DBG','dbg.html'));await pg.wait_for_timeout(300)
            await pg.evaluate("a=>{localStorage.setItem('lvf1set',JSON.stringify({track:a[0],tod:a[1],gfx:a[2],steer:'touch',assist:'full',voice:false,eng:false,traffic:'off'}))}",[t,tod,gfx])
            await pg.reload();await pg.wait_for_timeout(2500)
            await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(300)
            env=await pg.evaluate("()=>window.__ENV||null")
            views=await pg.evaluate(VIEWS)
            await pg.add_style_tag(content='body *{visibility:hidden !important} canvas{visibility:visible !important;position:fixed !important;z-index:99999 !important;left:0;top:0}')
            for name,v in views.items():
                await pg.evaluate("v=>{window.__AER=c=>{c.far=Math.max(c.far,30000);c.position.set(v[0],v[1],v[2]);c.lookAt(v[3],v[4],v[5]);c.updateProjectionMatrix()}}",v)
                await pg.wait_for_timeout(700 if gfx=='perf' else 2500)
                await pg.screenshot(path=H+f'/shots/{PRE}{t}_{tod}_{gfx}_{name}.png',timeout=180000)
            info=await pg.evaluate("()=>{let d=0,tr=0;const r=__t.scene;r.traverse(o=>{if(o.isMesh){d++;}});return d}")
            print(t,tod,gfx,'env',env,'meshes',info,errs[:2],flush=True);await pg.close()
        await b.close()
asyncio.run(main())

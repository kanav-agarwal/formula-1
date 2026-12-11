# aerial screenshots: python3 taer.py id[,id...]  -> shots/a_<id>_<n>.png (overview + 3 low obliques around the lap)
import asyncio,sys
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for t in sys.argv[1].split(','):
            pg=await b.new_page(viewport={'width':960,'height':600});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(300)
            await pg.evaluate("a=>{localStorage.setItem('lvf1set',JSON.stringify({track:a,tod:'day',gfx:'perf',steer:'touch',assist:'full',voice:false,eng:false,traffic:'off'}))}",t)
            await pg.reload();await pg.wait_for_timeout(2500)
            await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(300)
            env=await pg.evaluate("()=>window.__ENV||null")
            views=await pg.evaluate("""()=>{const T=__t,n=T.N;let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let i=0;i<n;i++){x0=Math.min(x0,T.PX[i]);x1=Math.max(x1,T.PX[i]);z0=Math.min(z0,T.PZ[i]);z1=Math.max(z1,T.PZ[i])}
              const cx=(x0+x1)/2,cz=(z0+z1)/2,R=Math.max(x1-x0,z1-z0);const v=[[cx,R*1.05,cz+R*.35,cx,0,cz]];
              for(const f of[.12,.45,.75]){const i=Math.floor(n*f),h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h);v.push([T.PX[i]-fx*120,70,T.PZ[i]-fz*120,T.PX[i]+fx*200,0,T.PZ[i]+fz*200])}
              return v}""")
            await pg.add_style_tag(content='body *{visibility:hidden !important} canvas{visibility:visible !important}')
            for k,v in enumerate(views):
                await pg.evaluate("v=>{window.__AER=c=>{c.far=Math.max(c.far,30000);c.position.set(v[0],v[1],v[2]);c.lookAt(v[3],v[4],v[5]);c.updateProjectionMatrix()}}",v)
                await pg.wait_for_timeout(900)
                await pg.screenshot(path=R+f'/shots/a_{t}_{k}.png')
            print(t,env,errs[:2]);await pg.close()
        await b.close()
asyncio.run(main())

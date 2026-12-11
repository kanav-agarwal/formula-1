import asyncio
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for steer in ['tilt','touch']:
            pg=await b.new_page(viewport={'width':844,'height':390},has_touch=True,is_mobile=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(300)
            await pg.evaluate("s=>{localStorage.setItem('lvf1set',JSON.stringify({track:'us-2023',tod:'night',gfx:'perf',steer:s,voice:false,eng:false,gridN:11,laps:3}))}",steer)
            await pg.reload();await pg.wait_for_timeout(2500)
            await pg.tap('[data-go=race]');await pg.tap('[data-start=race]');await pg.wait_for_timeout(1500);await pg.evaluate('()=>__t.adv(8)');await pg.wait_for_timeout(600)
            await pg.screenshot(path=R+f'/shots/pads_{steer}.png')
            if steer=='tilt':await pg.evaluate("()=>document.body.classList.remove('touchsteer')")
            r=await pg.evaluate("()=>['boostPad','brk','gas','boxPad','wheelpad'].map(id=>{const r=document.getElementById(id).getBoundingClientRect();return id+':'+[r.left,r.top,r.width,r.height].map(Math.round).join(',')})")
            print(steer,r,errs[:2]);await pg.close()
        await b.close()
asyncio.run(main())

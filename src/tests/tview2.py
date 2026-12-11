import asyncio,sys
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for spec in sys.argv[1].split(','):
            t,tod,sec,gq=spec.split(':')
            pg=await b.new_page(viewport={'width':800,'height':450});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(300)
            await pg.evaluate("a=>{localStorage.setItem('lvf1set',JSON.stringify({track:a[0],tod:a[1],gfx:a[2],steer:'touch',assist:'full',voice:false,eng:false,traffic:'off'}))}",[t,tod,gq])
            await pg.reload();await pg.wait_for_timeout(2500)
            await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(300)
            await pg.evaluate(f"()=>__t.adv({sec})");await pg.wait_for_timeout(9000)
            await pg.screenshot(path=R+f'/shots/q_{t}_{tod}_{gq}.png');print(t,errs[:2]);await pg.close()
        await b.close()
asyncio.run(main())

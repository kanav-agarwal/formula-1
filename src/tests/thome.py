import asyncio,sys
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for (w,h,t) in [(1280,720,'us-2023'),(844,390,'us-2023'),(960,540,'be-1925'),(390,844,'gb-1948')]:
            pg=await b.new_page(viewport={'width':w,'height':h},has_touch=(w<900),is_mobile=(w<900));errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(400)
            await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({gfx:'perf',track:t,tod:'sunset'}))}",t)
            await pg.reload();await pg.wait_for_timeout(int(sys.argv[1]) if len(sys.argv)>1 else 3000)
            await pg.screenshot(path=R+f'/shots/h_{w}x{h}.png');print(w,h,errs[:3]);await pg.close()
        await b.close()
asyncio.run(main())

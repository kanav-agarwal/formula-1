import asyncio,sys
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':400,'height':240});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)+' '+str(e.stack)[:400]))
        await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
        await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(200)
        await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf'}))}",sys.argv[1])
        await pg.reload();await pg.wait_for_timeout(2500);print(errs,await pg.evaluate("()=>[document.getElementById('boot').className,typeof __t,__t&&__t.state]"));await pg.screenshot(path=R+'/shots/err.png')
        await b.close()
asyncio.run(main())

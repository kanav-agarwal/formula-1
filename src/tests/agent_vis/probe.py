# python probe.py id 'js expression returning JSON' [dbgfile]
import asyncio,sys,os,json
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');R=os.path.dirname(os.path.dirname(H))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':640,'height':360});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
        await pg.goto('file:///'+H+'/'+(sys.argv[3] if len(sys.argv)>3 else 'dbg.html'));await pg.wait_for_timeout(300)
        await pg.evaluate("a=>{localStorage.setItem('lvf1set',JSON.stringify({track:a,tod:'day',gfx:'perf',steer:'touch',assist:'full',voice:false,eng:false,traffic:'off'}))}",sys.argv[1])
        await pg.reload();await pg.wait_for_timeout(2500)
        await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(300)
        print(json.dumps(await pg.evaluate(sys.argv[2]))[:6000],errs[:2]);await b.close()
asyncio.run(main())

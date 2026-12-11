import asyncio,sys
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for t in sys.argv[1].split(','):
            pg=await b.new_page(viewport={'width':960,'height':540})
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbgN.html');await pg.wait_for_timeout(200)
            await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf',steer:'touch',assist:'brake',voice:false,eng:false,tod:'day',trackT:'warm'}))}",t)
            await pg.reload();await pg.wait_for_timeout(2200)
            await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(200)
            await pg.evaluate("()=>__t.drive(150,27.8)")
            L=await pg.evaluate("()=>window.__LIM||[]")
            import collections;h=collections.Counter((x//10)*10 for x in L)
            print(t,len(L),'braking frames at 100 km/h; corner limit (km/h) they were braking for:',dict(sorted(h.items())))
            await pg.close()
        await b.close()
asyncio.run(main())

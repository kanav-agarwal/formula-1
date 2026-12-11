import asyncio,sys,json
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def run(b,page,t,cap):
    pg=await b.new_page(viewport={'width':960,'height':540});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    await pg.goto('file:///'+R+'/'+page);await pg.wait_for_timeout(200)
    await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf',steer:'touch',assist:'brake',voice:false,eng:false,tod:'day',trackT:'warm'}))}",t)
    await pg.reload();await pg.wait_for_timeout(2200)
    await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(200)
    r=await pg.evaluate("c=>__t.drive(150,c)",cap);await pg.close();r['err']=errs[:1];return r
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for t in sys.argv[1].split(','):
            for cap,lab in [(27.8,'slow 100 km/h'),(0,'flat out')]:
                o=await run(b,'dbgO.html',t,cap);n=await run(b,'dbgN.html',t,cap)
                print(f"{t} {lab:14} OLD brake {o['brakeFrac']*100:4.1f}% slow-brake-frames {o['brakeWhileSlow']:5} off {o['off']:5} wall {o['wall']:4} laps {o['lap']} | NEW brake {n['brakeFrac']*100:4.1f}% slow-brake-frames {n['brakeWhileSlow']:5} off {n['off']:5} wall {n['wall']:4} laps {n['lap']} {o['err']}{n['err']}")
        await b.close()
asyncio.run(main())

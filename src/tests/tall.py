import asyncio,json
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
IDS=[t['id'] for t in json.loads(open(R+'/tracks.js').read().split('=',1)[1].rstrip().rstrip(';'))]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for t in IDS:
            pg=await b.new_page(viewport={'width':960,'height':540});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(200)
            await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf',steer:'touch',assist:'full',voice:false,eng:false}))}",t)
            await pg.reload();await pg.wait_for_timeout(2200)
            r=await pg.evaluate("()=>({id:__t.TRK.id,ps:__t.PS,turns:__t.TLAB.length,lab:__t.TLAB.join(' ')})")
            if errs:print(t,'ERR',errs[:2]);await pg.close();continue
            await pg.click('[data-go=practice]',timeout=8000);await pg.click('[data-start=practice]',timeout=8000);await pg.wait_for_timeout(200)
            d=await pg.evaluate("()=>{__t.adv(40);return [__t.car.idx,Math.round(__t.car.v*3.6),+__t.car.lat.toFixed(1)]}")
            print(r['id'],'pits',('L' if r['ps']<0 else 'R'),'corners',r['turns'],'| after 40 s idx,kmh,lat',d,errs[:2])
            await pg.close()
        await b.close()
asyncio.run(main())

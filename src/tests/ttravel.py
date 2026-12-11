import asyncio
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':1280,'height':720});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
        await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(300)
        await pg.evaluate("()=>{localStorage.clear();localStorage.setItem('lvf1set',JSON.stringify({gfx:'perf'}))}");await pg.reload();await pg.wait_for_timeout(2500)
        print('loaded',await pg.evaluate("()=>[__t.TRK.id,__t.SET.tod,document.getElementById('hGp').textContent]"))
        await pg.click('.tc[data-id="it-1922"]');await pg.wait_for_timeout(300)
        print('preview',await pg.evaluate("()=>[document.getElementById('hGp').textContent,document.getElementById('miRace').textContent,document.querySelector('.tc.sel').dataset.id]"))
        await pg.screenshot(path=R+'/shots/travel_preview.png')
        await pg.click('[data-go=race]');await pg.wait_for_timeout(200)
        print('boot shown',await pg.evaluate("()=>[document.getElementById('boot').className,document.getElementById('bootT').textContent]"))
        await pg.wait_for_timeout(4000)
        print('after',await pg.evaluate("()=>[__t.TRK.id,__t.SET.tod,__t.SET.track,location.hash,document.querySelector('#v-race').classList.contains('on'),document.getElementById('boot').className]"))
        await pg.screenshot(path=R+'/shots/travel_after.png')
        await pg.click('#v-race .back');await pg.wait_for_timeout(300)
        print('home',await pg.evaluate("()=>[document.getElementById('hGp').textContent,document.querySelector('.tc.cur').dataset.id]"),errs)
        await b.close()
asyncio.run(main())

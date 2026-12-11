import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':1000,'height':560})
        await pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/vend/package/build/three.min.js',content_type='application/javascript'))
        await pg.goto('file:///home/claude/dbg3.html');await pg.wait_for_timeout(300)
        await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({track:t,tod:'day',gfx:'ultra'}))}",sys.argv[1])
        await pg.reload();await pg.wait_for_timeout(9000)
        await pg.evaluate("()=>{document.getElementById('start').style.display='none'}")
        await pg.wait_for_timeout(5000);await pg.screenshot(path='/home/claude/shots/car_close.png')
        await b.close()
asyncio.run(main())

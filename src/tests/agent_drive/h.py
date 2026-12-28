import asyncio,sys,json,os
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\','/')
IDS=["au-1953","cn-2004","jp-1962","us-2022","ca-1978","mc-1929","es-1991","at-1969","gb-1948","be-1925","hu-1986","nl-1948","it-1922","es-2026","az-2016","sg-2008","us-2012","mx-1962","br-1940","us-2023","qa-2004","ae-2009","bh-2002","sa-2021"]
ARGS=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
async def load(b,t,mode='practice',extra=None):
    pg=await b.new_page(viewport={'width':320,'height':180});pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    st={'track':t,'gfx':'perf','tod':'day','steer':'touch','assist':'full','voice':False,'eng':False,'pitdrv':'auto','wx':'clear','wx2':1}
    if extra: st.update(extra)
    # settings go in before the game starts, so one load is enough; frozen from the start: no frames are drawn that the test does not ask for
    pg.set_default_timeout(120000);await pg.add_init_script("localStorage.setItem('lvf1set',"+json.dumps(json.dumps(st))+");window.__FREEZE=true"+os.environ.get('JS','')+"")
    await pg.goto('file:///'+R+'/dbg_drive.html')
    if pg.errs: print(t,'PAGE ERROR',pg.errs[:2],flush=True)
    if await pg.evaluate("()=>!window.__t"): raise SystemExit(t+': the page did not start')
    await pg.click('[data-go=%s]'%mode);await pg.click('[data-start=%s]'%mode);await pg.wait_for_function("()=>__t.state==='play'")
    return pg
def run(main):
    async def m():
        async with async_playwright() as p:
            b=await p.chromium.launch(args=ARGS)
            await main(b)
            await b.close()
    asyncio.run(m())

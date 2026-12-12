import os,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\','/')
SH=R+'/tests/agent_ui/shots'
ARGS=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
async def newpage(b,w=480,h=270,touch=False,page='dbg_ui.html'):
    ctx=await b.new_context(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch)
    pg=await ctx.new_page();errs=[];pg.errs=errs
    pg.on('pageerror',lambda e:errs.append('PE '+str(e)[:200]))
    pg.on('console',lambda m:errs.append(m.type+' '+m.text[:200]) if m.type in('error','warning') else None)
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    pg.url0='file:///'+R+'/'+page
    await pg.goto(pg.url0,wait_until="domcontentloaded",timeout=90000);await pg.wait_for_timeout(300)
    return pg
async def setup(pg,wait=2500,**kw):
    s=dict(gfx='perf',steer='touch',assist='full',voice=False,eng=False);s.update(kw)
    await pg.evaluate("s=>localStorage.setItem('lvf1set',JSON.stringify(s))",s)
    await pg.reload(wait_until="domcontentloaded",timeout=90000);await pg.wait_for_function("()=>window.__t",timeout=90000);await pg.wait_for_timeout(wait)
async def start(pg,mode):
    await pg.evaluate(f"document.querySelector('[data-go={mode}]').click()");await pg.wait_for_timeout(200);await pg.evaluate(f"document.querySelector('[data-start={mode}]').click()");await pg.wait_for_timeout(500)

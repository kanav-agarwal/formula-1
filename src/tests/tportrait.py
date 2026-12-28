# Always landscape: python tests/tportrait.py [shots|tablet|desktop|menu|race|podium|all]   (run tests/agent_drive/mkdrive.py first)
# The upright phone must show the same picture as the phone on its side; taps, the touch wheel, scrolling and turning the phone during a race must work.
# Pictures: shots/land_<size>_<step>.png; the upright ones are turned back so they can be compared. PAGE=file tests another debug page.
import asyncio,sys,json,os,io
from playwright.async_api import async_playwright
from PIL import Image,ImageChops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
PAGE=os.environ.get('PAGE',R+'/dbg_drive.html');TAG=os.environ.get('TAG','land')
ARGS=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
bad=[]
def ok(c,t):
    print(('ok   ' if c else 'FAIL ')+t,flush=True)
    if not c:bad.append(t)
async def page(b,w,h,boot=False,init='',**set):
    touch=w!=1280
    cx=await b.new_context(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch);pg=await cx.new_page();pg.set_default_timeout(60000);pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.sz=(w,h)
    await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
    st={'track':'be-1925','gfx':'perf','tod':'day','steer':'touch','assist':'full','voice':False,'eng':False,'pitdrv':'auto','gridN':5,'laps':3};st.update(set)
    await pg.add_init_script("localStorage.setItem('lvf1set',"+json.dumps(json.dumps(st))+");window.__FREEZE=true;"+init)
    if boot:# the page as it stands before the game script runs
        html=open(PAGE,encoding='utf-8').read().replace('<script>\n{\nconst $=id=>','<script type="text/plain">\n{\nconst $=id=>')
        open(R+'/dbg_boot.html','w',encoding='utf-8').write(html);await pg.goto('file:///'+R+'/dbg_boot.html')
    else:await pg.goto('file:///'+PAGE);await pg.wait_for_timeout(1500)
    return pg
async def shot(pg,name):
    # drawing in software is slow: only a few frames, just before the picture
    if name!='boot':await pg.evaluate("()=>new Promise(f=>{window.__DRAW=true;let n=0;const t=()=>++n>3?(window.__DRAW=false,f()):requestAnimationFrame(t);requestAnimationFrame(t)})")
    rot=await pg.evaluate("()=>{const m=new DOMMatrix(getComputedStyle(document.body).transform);return Math.round(Math.atan2(m.b,m.a)*180/Math.PI+360)%360}")
    im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
    if rot:im=im.rotate(rot,expand=True)# PIL turns the other way round, so this puts it upright
    p=R+'/shots/%s_%dx%d_%s.png'%(TAG,*pg.sz,name);im.save(p)
    # what is compared leaves out the moving 3D picture, the random tip and the starting order
    await pg.evaluate("()=>{const s=document.createElement('style');s.id='cmp';s.textContent='#gl,#hud,#bTip,.bs,.bl i,#bMap,#pInfo,.pinfo{visibility:hidden!important}';document.head.append(s)}")
    im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB');await pg.evaluate("()=>document.getElementById('cmp').remove()")
    return im.rotate(rot,expand=True) if rot else im
def diff(a,b):
    if a.size!=b.size:return 999
    d=ImageChops.difference(a,b).convert('L');h=d.histogram();return sum(h[30:])/(d.width*d.height)*100
async def tour(b,w,h,race=True):
    S={};pg=await page(b,w,h,boot=True);await pg.wait_for_timeout(300);S['boot']=await shot(pg,'boot');await pg.context.close()
    pg=await page(b,w,h);await pg.wait_for_timeout(1500);S['home']=await shot(pg,'home')
    press=pg.tap if w!=1280 else pg.click
    for v in('driver','settings','race'):
        await press({'driver':'#meBtn'}.get(v,'#v-home [data-go=%s]'%v));await pg.wait_for_timeout(300);S[v]=await shot(pg,v)
        if v!='race':await press('#v-%s .back'%v);await pg.wait_for_timeout(200)
    if race:
        await press('[data-start=race]');await pg.wait_for_timeout(1500);S['play']=await shot(pg,'play')
        await press('#menuBtn');await pg.wait_for_timeout(500);S['pause']=await shot(pg,'pause')
        await pg.evaluate("()=>{__t.ev(\"resumeNow();for(const id of['results'])$(id).classList.add('on');state='results'\")}");await pg.wait_for_timeout(500);S['results']=await shot(pg,'results')
    ok(not pg.errs,'%dx%d no page errors %s'%(w,h,pg.errs[:2]));await pg.context.close();return S
async def shots(b):
    A=await tour(b,844,390);B=await tour(b,390,844)
    for k in A:d=diff(A[k],B[k]);ok(B[k].size==(844,390) and d<1.5,'upright phone matches the phone on its side: %s (%.2f%% of the picture differs)'%(k,d))
async def tablet(b):
    B=await tour(b,820,1180);ok(all(i.size==(1180,820) for i in B.values()),'upright tablet is landscape')
async def desktop(b):await tour(b,1280,720)
RECT="s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.left,r.top,r.width,r.height]}"
async def swipe(pg,x0,y0,x1,y1):
    c=await pg.context.new_cdp_session(pg);t=lambda k,x,y:c.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[] if k=='touchEnd' else [{'x':x,'y':y}]})
    await t('touchStart',x0,y0)
    for i in range(1,13):await t('touchMove',x0+(x1-x0)*i/12,y0+(y1-y0)*i/12);await pg.wait_for_timeout(16)
    return t
async def menu(b):
    for w,h in((390,844),(844,390)):
        up=h>w;pg=await page(b,w,h);await pg.tap('#v-home [data-go=settings]');await pg.wait_for_timeout(300)
        s="()=>{const e=[...document.querySelectorAll('#v-settings,#v-settings *')].filter(e=>e.scrollHeight>e.clientHeight+20&&/auto|scroll/.test(getComputedStyle(e).overflowY))[0];if(!e)return null;const r=e.getBoundingClientRect();return[e.scrollTop,r.left+r.width/2,r.top+r.height/2]}"
        a=await pg.evaluate(s);x,y=a[1],a[2]
        t=await swipe(pg,x,y,*((x+110,y) if up else (x,y-110)));await t('touchEnd',0,0);await pg.wait_for_timeout(400);c=await pg.evaluate(s);ok(c[0]>60,'%dx%d settings list scrolls with the finger: %d px'%(w,h,c[0]))
        await pg.tap('#v-settings .back');await pg.wait_for_timeout(200);f="()=>document.querySelector('.strip').scrollLeft";a=await pg.evaluate(f)
        r=await pg.evaluate(RECT,'.strip');x,y=r[0]+r[2]/2,r[1]+r[3]/2;t=await swipe(pg,x,y,*((x,y-150) if up else (x-150,y)));await t('touchEnd',0,0);await pg.wait_for_timeout(700);c=await pg.evaluate(f);ok(abs(c-a)>60,'%dx%d calendar scrolls sideways: %d to %d px'%(w,h,a,c))
        ok(not pg.errs,'no page errors');await pg.context.close()
INFO="()=>{const s=document.getElementById('stage');const m=new DOMMatrix(getComputedStyle(document.body).transform);const r=document.body.getBoundingClientRect();return{rot:(Math.round(Math.atan2(m.b,m.a)*180/Math.PI)+360)%360,stage:[s.clientWidth,s.clientHeight],hud:[__t.ev('W'),__t.ev('H')],sr:__t.ev('stageRot'),base:__t.ev('baseAng'),ang:screen.orientation.angle,vp:[innerWidth,innerHeight],box:[r.left,r.top,r.width,r.height]}}"
async def race(b):
    nofs="Element.prototype.requestFullscreen=undefined;"
    for w,h in((390,844),(844,390)):
        up=h>w;pg=await page(b,w,h,init=nofs);await pg.tap('#v-home [data-go=race]');await pg.tap('[data-start=race]');await pg.wait_for_timeout(500);ok(await pg.evaluate("()=>__t.state")=='play','%dx%d taps start the race'%(w,h))
        r=await pg.evaluate(RECT,'#wheelpad');x,y=r[0]+r[2]/2,r[1]+r[3]/2
        for sg in(1,-1):
            t=await swipe(pg,x,y,*((x,y+sg*40) if up else (x+sg*40,y)));v=await pg.evaluate("()=>__t.P.wheel");await t('touchEnd',0,0);ok(v*sg>.2,'%dx%d wheel pad dragged to the %s: %.2f'%(w,h,'right' if sg>0 else 'left',v))
        # turned during the race: the picture must stay where it is on the phone, landscape every time
        for vw,vh in((h,w),(w,h)):
            await pg.set_viewport_size({'width':vw,'height':vh});await pg.wait_for_timeout(700);i=await pg.evaluate(INFO)
            ok(i['stage']==[844,390]==i['hud'] and i['box']==[0,0,vw,vh] and (i['rot']+i['ang']-i['base'])%360==0 and i['sr']==i['rot'],'screen turned to %dx%d: %s'%(vw,vh,i))
        i0=await pg.evaluate(INFO)
        if up:# gravity: held with the left edge up means the picture is upside down, so it turns over once; the right edge up is correct
            g="g=>{const e=new Event('deviceorientation');e.alpha=0;e.beta=0;e.gamma=g;dispatchEvent(e);__t.car.v=0;for(let k=0;k<90;k++)__t.ev('recentre(1/60)')}"
            await pg.evaluate(g,-80);i=await pg.evaluate(INFO);ok(i['rot']==90,'held the expected way: stays %s'%i['rot'])
            await pg.evaluate(g,80);i=await pg.evaluate(INFO);ok(i['rot']==270 and i['sr']==270 and i['box']==[0,0,w,h],'held the other way: turns over to %s'%i['rot']);pg.sz=(w,h+0);await shot(pg,'over')
            r=await pg.evaluate(RECT,'#wheelpad');x,y=r[0]+r[2]/2,r[1]+r[3]/2;t=await swipe(pg,x,y,x,y-40);v=await pg.evaluate("()=>__t.P.wheel");await t('touchEnd',0,0);ok(v>.2,'wheel pad still steers the right way: %.2f'%v)
            await pg.evaluate(g,80);i=await pg.evaluate(INFO);ok(i['rot']==270,'and does not turn again')
        await pg.tap('#menuBtn');await pg.wait_for_timeout(300);await pg.tap('#quit');await pg.tap('#quit');await pg.wait_for_timeout(300);i=await pg.evaluate(INFO);ok(i['rot']==(90 if up else 0) and i['base'] is None,'back in the menu: %s'%i['rot'])
        ok(not pg.errs,'no page errors %s'%pg.errs[:2]);await pg.context.close()
async def podium(b):
    # Android: full screen, then the lock turns the screen; here it ends up the other way round (270), so the picture must follow the screen
    lock="Element.prototype.requestFullscreen=()=>Promise.resolve();ScreenOrientation.prototype.lock=function(t){window.__LOCK=t;return new Promise(f=>window.__LOCKED=f)};"
    pg=await page(b,390,844,init=lock);await pg.tap('#v-home [data-go=race]');await pg.tap('[data-start=race]');await pg.wait_for_timeout(400)
    c=await pg.context.new_cdp_session(pg);await c.send('Emulation.setDeviceMetricsOverride',{'width':844,'height':390,'deviceScaleFactor':1,'mobile':True,'screenOrientation':{'type':'landscapeSecondary','angle':270}})
    await pg.wait_for_timeout(500);a=await pg.evaluate(INFO);await pg.evaluate("()=>window.__LOCKED&&__LOCKED()");await pg.wait_for_timeout(700);i=await pg.evaluate(INFO)
    ok(i['rot']==0 and i['base']==270 and i['stage']==[844,390],'orientation lock (%s): turned %s before, %s after'%(await pg.evaluate("()=>window.__LOCK"),a['rot'],i['rot']));await pg.context.close()
    pg=await page(b,390,844,init="Element.prototype.requestFullscreen=undefined;",sound=False,form=False);await pg.tap('#v-home [data-go=race]');await pg.tap('[data-start=race]');await pg.wait_for_timeout(400)
    await pg.evaluate("()=>{window.__FREEZE=false;__t.ev(`raceState='race';[car,...ai].forEach((c,k)=>{c.finish=270+k*2.7;c.lapsAt=RL;c.lap=RL;c.stops=1;c.pen=0;c.used=new Set(['M','H']);c.best=90+k});finishRace()`)}")
    await pg.wait_for_function("()=>__t.ev('state')==='ceremony'");await pg.evaluate("()=>__t.ev(`window.TSC=.04;while(CER&&CER.t<12)cereTick(1/30)`)");await pg.wait_for_timeout(1500);await shot(pg,'podium')
    await pg.tap('#cGo');await pg.wait_for_function("()=>__t.ev('state')==='results'");await pg.wait_for_timeout(500);i=await pg.evaluate(INFO);ok(i['rot']==90 and i['stage']==[844,390],'podium, then the results: landscape')
    q="()=>document.getElementById('results').scrollTop";t=await swipe(pg,150,500,300,500);await t('touchEnd',0,0);await pg.wait_for_timeout(500);v=await pg.evaluate(q);ok(v>60,'results page scrolls: %d px'%v);await shot(pg,'results2')
    ok(not pg.errs,'no page errors %s'%pg.errs[:2]);await pg.context.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);w=sys.argv[1:] or ['all']
        for n,f in(('shots',shots),('tablet',tablet),('desktop',desktop),('menu',menu),('race',race),('podium',podium)):
            if n in w or 'all' in w:await f(b)
        await b.close()
    print('%d failed'%len(bad),bad)
asyncio.run(main())

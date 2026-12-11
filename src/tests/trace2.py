import asyncio,sys
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for t in sys.argv[1].split(','):
            pg=await b.new_page(viewport={'width':480,'height':270});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbg3.html');await pg.wait_for_timeout(400)
            await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf',tod:'day',steer:'touch',assist:'full',voice:false,eng:false,gridN:21,rules:'casual',laps:3,slot:'mid',aiLevel:'mid'}))}",t)
            await pg.reload();await pg.wait_for_timeout(2500)
            await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_timeout(600)
            walls={};
            for i in range(60):
                w=await pg.evaluate("()=>{__t.adv(10);return [__t.ai.filter(c=>c.wall).length,__t.ai.filter(c=>__t.surfAt(c)).length,__t.ai.filter(c=>c.out).length]}")
                walls[i]=w
                if await pg.evaluate("()=>__t.rs")=='done':break
            r=await pg.evaluate("""()=>{const all=[__t.car,...__t.ai];return all.map(c=>({c:c.code||'VER*',b:c===__t.car?__t.best.t:c.best,f:c.finish,out:c.out,why:c.failWhy||c.outWhy||'',d:+(c.dmg||0).toFixed(2)})).sort((a,b)=>(a.f??1e9)-(b.f??1e9))}""")
            fin=[x for x in r if x['f']];outs=[x for x in r if x['out']]
            wsum=sum(v[0] for v in walls.values());osum=sum(v[1] for v in walls.values())
            print(t,'state',await pg.evaluate("()=>__t.rs"),'finished',len(fin),'out',[(x['c'],x['why']) for x in outs],'wall-samples',wsum,'offtrack-samples',osum)
            print('   top5',[(x['c'],round(x['b'],2) if x['b'] and x['b']<1e8 else None) for x in r[:5]],'dmg>0.3',[x['c'] for x in r if x['d']>.3],errs[:3])
            await pg.close()
        await b.close()
asyncio.run(main())

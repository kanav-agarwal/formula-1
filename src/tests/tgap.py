import asyncio,sys,statistics
from playwright.async_api import async_playwright
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for t in sys.argv[1].split(','):
            pg=await b.new_page(viewport={'width':960,'height':540});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
            await pg.goto('file:///'+R+'/dbgG.html');await pg.wait_for_timeout(200)
            await pg.evaluate("t=>{localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf',tod:'day',steer:'touch',assist:'full',voice:false,eng:false,gridN:21,rules:'casual',laps:5,slot:'last',aiLevel:'mid'}))}",t)
            await pg.reload();await pg.wait_for_timeout(2200)
            await pg.click('[data-go=race]');await pg.click('[data-start=race]');await pg.wait_for_timeout(300)
            await pg.evaluate("()=>__t.adv(40)")  # get going, field spread out
            S=await pg.evaluate("()=>__t.adv(60)");print(t,"state",await pg.evaluate("()=>__t.rs"),"samples",len(S))
            if not S:await pg.close();continue
            # only stretches following the same car
            def stats(col):
                ch=[];prev=None
                for r in S:
                    if prev and r[0]==prev[0] and r[col]>=0 and prev[col]>=0:ch.append(abs(r[col]-prev[col]))
                    prev=r
                return (statistics.mean(ch),max(ch)) if ch else (0,0)
            o=stats(1);n=stats(2)
            print(f"{t}: {len(S)} samples | OLD distance/speed: avg change {o[0]*1000:.0f} ms per 1/20 s, biggest jump {o[1]:.2f} s | NEW timing: avg change {n[0]*1000:.0f} ms, biggest jump {n[1]:.2f} s",errs[:1])
            ex=[r for r in S if r[0]==S[len(S)//2][0]][:400:40];print('   sample (car, old, new, km/h):',[(r[0],round(r[1],2),round(r[2],2),round(r[3]*3.6)) for r in ex])
            await pg.close()
        await b.close()
asyncio.run(main())

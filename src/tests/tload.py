# the loading screens: python tests/tload.py [ids] -> shots/load_title_<w>.png (opening the game) and shots/load_<id>_<w>.png (travelling
# to a circuit) from the built page with the game held back,
# then real starts of the build: first paint, time until ready, and that the screen goes away. Run build.py first.
import asyncio,sys,os,http.server,threading,functools,re
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');IDS=(sys.argv[1] if len(sys.argv)>1 else 'gb-1948,mc-1929,bh-2002').split(',')
s=open(R+'/dist/index.html',encoding='utf-8').read();i=s.index('id="game">')+10;open(R+'/dist/_hold.html','w',encoding='utf-8').write(s[:i]+s[s.index('</script>',i):])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=R+'/dist'));threading.Thread(target=sv.serve_forever,daemon=True).start();U='http://127.0.0.1:%d/'%sv.server_port
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
        async def shot(t,w,h,trip=1):
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=w<1000,service_workers='block');pg=await c.new_page()
            await pg.add_init_script("localStorage.setItem('lvf1set',JSON.stringify({track:'%s'}));localStorage.setItem('lvf1load','5');"%t+("sessionStorage.setItem('lvf1trip','1')" if trip else ''))
            await pg.goto(U+'_hold.html');await pg.wait_for_timeout(2900);await pg.screenshot(path=f'{R}/shots/load_{t if trip else 'title'}_{w}.png');await c.close()
        await asyncio.gather(*[shot(t,w,h) for t,(w,h) in zip(IDS*2,[(1280,720),(844,390)])])
        await asyncio.gather(*[shot(IDS[0],w,h,0) for w,h in [(844,390),(1280,720),(1920,1080)]])
        for t in IDS:
            c=await b.new_context(viewport={'width':1280,'height':720},service_workers='block');pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
            await pg.add_init_script("localStorage.setItem('lvf1set',JSON.stringify({track:'%s',gfx:'bal'}))"%t);await pg.goto(U,wait_until='commit')
            await pg.wait_for_function("()=>document.getElementById('boot')&&!document.getElementById('boot').classList.contains('on')",timeout=60000)
            print(t,await pg.evaluate("()=>({firstPaint:performance.getEntriesByType('paint')[0].startTime|0,ready:localStorage.getItem('lvf1load'),err:document.getElementById('err').style.display})"),er,flush=True);await c.close()
        await b.close()
asyncio.run(main());os.remove(R+'/dist/_hold.html')

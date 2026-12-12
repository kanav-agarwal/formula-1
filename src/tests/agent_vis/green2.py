import asyncio,sys,os,json
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');R=os.path.dirname(os.path.dirname(H))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':640,'height':360});pg.set_default_timeout(300000)
        await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
        await pg.goto('file:///'+H+'/dbg.html');await pg.wait_for_timeout(300)
        await pg.evaluate("a=>{localStorage.setItem('lvf1set',JSON.stringify({track:a,tod:'day',gfx:'perf',steer:'touch',assist:'full',voice:false,eng:false,traffic:'off'}))}",'gb-1948')
        await pg.reload();await pg.wait_for_timeout(2500)
        await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(300)
        await pg.add_style_tag(content='body *{visibility:hidden !important} canvas{visibility:visible !important}')
        await pg.evaluate("()=>{const T=__t,i=Math.floor(T.N*.03),h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h);window.__AER=c=>{c.position.set(T.PX[i]-fx*6,2.2,T.PZ[i]-fz*6);c.lookAt(T.PX[i]+fx*120,1.2,T.PZ[i]+fz*120);c.updateProjectionMatrix()}}")
        tests={'base':"()=>0",'noground':"()=>{__t.scene.traverse(o=>{if(o.isMesh&&o.geometry.parameters&&o.geometry.parameters.width===12000)o.visible=false})}",
          'info':"()=>{const g=window.__t.scene;const gl=document.querySelector('canvas').getContext('webgl2')||document.querySelector('canvas').getContext('webgl');return {depth:gl.getParameter(gl.DEPTH_BITS),cam:[__t.camera.position.y,__t.camera.near,__t.camera.far]}}"}
        for k,js in tests.items():
          r=await pg.evaluate(js);await pg.wait_for_timeout(1500)
          await pg.screenshot(path=H+f'/shots/green_{k}.png');print(k,r,flush=True)
        await b.close()
asyncio.run(main())

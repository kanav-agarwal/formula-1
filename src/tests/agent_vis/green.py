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
        for f in [.03,.2]:
          await pg.evaluate("f=>{const T=__t,i=Math.floor(T.N*f),h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h);window.__AER=c=>{c.position.set(T.PX[i]-fx*6,2.2,T.PZ[i]-fz*6);c.lookAt(T.PX[i]+fx*120,1.2,T.PZ[i]+fz*120);c.updateProjectionMatrix()}}",f)
          await pg.wait_for_timeout(1500)
          info=await pg.evaluate("()=>({car:[__t.car.idx,__t.car.surf,__t.car.v],fog:[__t.scene.fog.near,__t.scene.fog.far]})")
          await pg.screenshot(path=H+f'/shots/green_{f}.png');print(f,info,flush=True)
          r=await pg.evaluate("()=>{const T=__t,out=[];const cam=T.camera;T.scene.traverse(o=>{if(o.isMesh&&o.geometry&&o.geometry.boundingSphere){const s=o.geometry.boundingSphere;out.push([o.material.type,o.material.map?o.material.map.image&&o.material.map.image.width:0,+s.radius.toFixed(0),o.frustumCulled,o.visible,o.material.transparent,o.material.opacity,o.renderOrder])}});return {near:cam.near,far:cam.far,list:out.filter(x=>x[2]>500)}}")
          print(r,flush=True)
        await b.close()
asyncio.run(main())

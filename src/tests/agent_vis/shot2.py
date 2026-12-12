# python shot2.py id:tod:gfx[,..]  -> shots/osm_<id>_<tod>_<gfx>_<view>.png ; prints stats JSON
import asyncio,sys,os,json
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');R=os.path.dirname(os.path.dirname(H))
VIEWS="""()=>{const T=__t,n=T.N;let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let i=0;i<n;i++){x0=Math.min(x0,T.PX[i]);x1=Math.max(x1,T.PX[i]);z0=Math.min(z0,T.PZ[i]);z1=Math.max(z1,T.PZ[i])}
 const cx=(x0+x1)/2,cz=(z0+z1)/2,R=Math.max(x1-x0,z1-z0);const v={ov:[cx,R*1.05,cz+R*.35,cx,0,cz]};
 [.25,.65].forEach((f,k)=>{const i=Math.floor(n*f),h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h);v['ob'+k]=[T.PX[i]-fx*120,70,T.PZ[i]-fz*120,T.PX[i]+fx*200,0,T.PZ[i]+fz*200]});
 {const i=Math.floor(n*.45),h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h);v.gr=[T.PX[i]-fx*7,2.0,T.PZ[i]-fz*7,T.PX[i]+fx*120,1.0,T.PZ[i]+fz*120]}
 {const i=(T.N-60)%n,h=T.HD[i],fx=Math.cos(h),fz=Math.sin(h),rx=-fz,rz=fx,s=T.PS;v.pit=[T.PX[i]-rx*s*25-fx*60,32,T.PZ[i]-rz*s*25-fz*60,T.PX[i]+rx*s*20+fx*40,3,T.PZ[i]+rz*s*20+fz*40]}
 return v}"""
STATS="""()=>{const T=__t,E=T.ENV;if(!E)return {env:false};const S=T.SC,gx=x=>x*S,gz=y=>-y*S;
 const inside=(r,x,y)=>{let c=false;for(let i=0,j=r.length-2;i<r.length;j=i,i+=2){const xi=r[i],yi=r[i+1],xj=r[j],yj=r[j+1];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c}return c};
 let tw=0;const TR=T.ENVTREES||[];for(const t of TR){const x=t[0]/S,y=-t[1]/S;for(const r of E.w)if(inside(r,x,y)){tw++;break}}
 let gp=null;T.scene.traverse(o=>{if(o.isMesh&&o.geometry.parameters&&o.geometry.parameters.width===12000)gp=o});
 let terrBelow=0,tot=0;const e=E.e;for(let j=0;j<40;j++)for(let i=0;i<40;i++){const x=gx(e.x0+(e.x1-e.x0)*(i+.5)/40),z=gz(e.y0+(e.y1-e.y0)*(j+.5)/40);tot++;if(T.terrH(x,z)<(gp?gp.position.y:-1e9))terrBelow++}
 let wNear=0;for(const r of E.w){for(let k=0;k<r.length;k+=2){if(T.nearTrack(gx(r[k]),gz(r[k+1]),T.WALL+40)){wNear++;break}}}
 return {env:true,info:window.__ENV,treesInWater:tw,trees:TR.length,groundY:gp&&gp.position.y,terrBelowGroundFrac:+(terrBelow/tot).toFixed(2),waterPolysNearTrack:wNear+'/'+E.w.length}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for spec in sys.argv[1].split(','):
            t,tod,gfx=spec.split(':')
            try:
              pg=await b.new_page(viewport={'width':960,'height':540});pg.set_default_timeout(400000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
              await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'))
              await pg.goto('file:///'+H+'/dbg2.html');await pg.wait_for_timeout(300)
              await pg.evaluate("a=>{localStorage.setItem('lvf1set',JSON.stringify({track:a[0],tod:a[1],gfx:a[2],steer:'touch',assist:'full',voice:false,eng:false,traffic:'off'}))}",[t,tod,gfx])
              await pg.reload();await pg.wait_for_timeout(3000)
              await pg.click('[data-go=practice]');await pg.click('[data-start=practice]');await pg.wait_for_timeout(500)
              st=await pg.evaluate(STATS)
              views=await pg.evaluate(VIEWS)
              await pg.add_style_tag(content='body *{visibility:hidden !important} canvas{visibility:visible !important}')
              ri={}
              for name,v in views.items():
                if os.environ.get('VIEWS') and name not in os.environ['VIEWS'].split(','):continue
                await pg.evaluate("v=>{window.__AER=c=>{c.far=Math.max(c.far,30000);c.position.set(v[0],v[1],v[2]);c.lookAt(v[3],v[4],v[5]);c.updateProjectionMatrix()}}",v)
                await pg.wait_for_timeout(800 if gfx=='perf' else 3000)
                if name in('ov','gr'):ri[name]=await pg.evaluate("()=>{const i=__t.R3.info;return [i.render.calls,i.render.triangles,i.memory.geometries,i.memory.textures]}")
                await pg.screenshot(path=H+f'/shots/osm_{t}_{tod}_{gfx}_{name}.png')
              print(json.dumps({'id':t,'tod':tod,'gfx':gfx,'stats':st,'calls_tris_geo_tex':ri,'errs':errs[:2]}),flush=True);await pg.close()
            except Exception as ex:print(t,'FAILED',repr(ex)[:200],flush=True)
        await b.close()
asyncio.run(main())

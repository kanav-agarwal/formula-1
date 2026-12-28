# memory after loading (MB): python tmem.py ids [gfx]
import sys;from h import *;import h
h.ARGS.append('--enable-precise-memory-info')
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'practice',{'gfx':sys.argv[2] if len(sys.argv)>2 else 'perf','traffic':'off'});c=await pg.context.new_cdp_session(pg);await c.send('HeapProfiler.collectGarbage')
        print(t,await pg.evaluate("()=>__t.ev(`(()=>{let b=0,s=new Set(),tx=0,ts=new Set();scene.traverse(o=>{if(!o.geometry)return;for(const a of Object.values(o.geometry.attributes))if(a.array&&!s.has(a.array)){s.add(a.array);b+=a.array.byteLength}for(const m of [].concat(o.material))for(const k in m)if(m[k]&&m[k].isTexture&&m[k].image&&!ts.has(m[k])){ts.add(m[k]);tx+=(m[k].image.width||0)*(m[k].image.height||0)*5.3}});const e=performance.getEntriesByType('navigation')[0];return 'script heap '+(performance.memory.usedJSHeapSize/1e6|0)+' geometry '+(b/1e6|0)+' textures '+(tx/1e6|0)})()`)"),pg.errs[:1],flush=True);await pg.close()
run(main)

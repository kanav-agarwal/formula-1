import sys,json;from h import *
JS=r"""([a,b,secs])=>{const T=__t;const rows={};T.drive(secs,{rec:(c)=>{if(c.idx>=a&&c.idx<=b&&!rows[c.idx]){const AB=T.assistBrake(c,c.v);rows[c.idx]=[c.idx,Math.round(c.v*3.6),+c.lat.toFixed(1),+c.slide.toFixed(2),+(T.KA[c.idx]*1000).toFixed(1),+(T.KS[c.idx]*1000).toFixed(1),Math.round(T.VL[c.idx]*3.6),Math.round(AB.limit*3.6),+AB.brk.toFixed(2),+T.P.wheel.toFixed(2)]}}});return Object.values(rows).filter((r,k)=>k%3==0)}"""
async def main(b):
    t,a,bb,secs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
    pg=await load(b,t,'practice',{'traffic':'off'})
    print('idx kmh lat slide KA*1e3 KS*1e3 VL assistLimit brk wheel')
    for r in await pg.evaluate(JS,[a,bb,secs]):print(r)
    await pg.close()
run(main)

import sys,json;from h import *
JS=r"""()=>{const T=__t;const ev=[];let lastB=null;T.P.wheel=0;T.drive(12,{ap:false,rec:(c,v0,h0,t)=>{const b=T.B;if(b&&b!==lastB)ev.push([+t.toFixed(2),b.a,b.b,c.idx,+c.lat.toFixed(2),Math.round(c.v*3.6),+T.lapT.toFixed(2),T.lapOn]);lastB=b}});return ev}"""
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'practice',{'traffic':'off'})
        print(t,json.dumps(await pg.evaluate(JS)));await pg.close()
run(main)

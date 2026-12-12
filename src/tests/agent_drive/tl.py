import sys,json;from h import *
JS=r"""(G)=>{const T=__t;const ev=[];let lastB=null,maxl=0,mi=0;T.drive(40,{G,rec:(c,v0,h0,t)=>{if(Math.abs(c.lat)>maxl){maxl=Math.abs(c.lat);mi=[c.idx,+t.toFixed(2),c.pit,Math.round(c.v*3.6)]}const b=T.B;if(b&&b!==lastB)ev.push([+t.toFixed(2),b.a,b.b,c.idx,+c.lat.toFixed(2),c.pit,T.rs,+T.lapT.toFixed(2)]);lastB=b}});return {ev,maxl,mi,N:T.N,PIT_OUT:T.PIT_OUT,PIT_IN:T.PIT_IN,START_I:T.START_I,PS:T.PS}}"""
async def main(b):
    t=sys.argv[1];mode=sys.argv[2]
    for G in [6,3,12]:
        pg=await load(b,t,mode,{'gridN':21,'laps':3,'rules':'casual','slot':'mid','aiLevel':'mid'} if mode=='race' else None)
        print(t,mode,'G',G,json.dumps(await pg.evaluate(JS,G)))
        await pg.close()
run(main)

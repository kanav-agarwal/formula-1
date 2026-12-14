# signed curvature toward the pit side near the start line (radius m, + = bends toward the pit side; 0 = straight): python tpitgeo.py all
import sys;from h import *
from tids import ALL
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1]).split(','):
        pg=await load(b,t,'race',{'gridN':1,'laps':3,'form':False})
        r=await pg.evaluate("""()=>__t.ev(`(()=>{const o=[];for(let k=-280;k<=160;k+=10){let m=0;for(let q=0;q<10;q++){const i=(k+q+N)%N,j=(i+1)%N;let d=HD[j]-HD[i];while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;const ks=-d/DS*PS;if(Math.abs(ks)>Math.abs(m))m=ks}o.push(Math.abs(m)<1/400?0:Math.round(1/m))}return [PS,WALL,o.join(' ')]})()`)""")
        print(t,r,flush=True);await pg.close()
run(main)

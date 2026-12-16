# first 75 s of a 22-car race: contacts, hard wall hits, retirements and penalties: python tlap1.py ids [runs]
import sys;from h import *
JS=r"""()=>{const T=__t,E=T.ev;E("window.__ct=[];{const j0=judge;judge=(a,b,J)=>{if(J>2.5&&!(a.__l>time||b.__l>time)){a.__l=b.__l=time+1;__ct.push([nm(a),nm(b),+J.toFixed(1),a.idx,Math.round(a.v*3.6),Math.round(b.v*3.6),+a.lat.toFixed(1),+b.lat.toFixed(1),+raceT.toFixed(1)])}return j0(a,b,J)}}");
 const all=[T.car,...T.ai];let hard=0,w=new Map(),tt=0;T.drive(80,{rec:()=>{tt+=1/120;for(const c of all)if(c.wall&&c.wallV>10&&(w.get(c)||-9)<tt-1){w.set(c,tt);hard++}}});
 return [E('__ct'),hard,E("[car,...ai].filter(c=>c.out).length"),E("rcAll.filter(x=>/Penalty/.test(x)).length"),E("[car,...ai].filter(c=>c===car||c.lap>=0).length"),E("raceT")]}"""
async def main(b):
    S=[0,0,0,0];D=len(sys.argv)>3
    for t in sys.argv[1].split(','):
        for k in range(int(sys.argv[2]) if len(sys.argv)>2 else 1):
            pg=await load(b,t,'race',{'gridN':21,'laps':10,'rules':'standard','stewards':True,'dmg':'light','vsc':False,'fails':False,'slot':'back','aiLevel':'mid','form':False})
            r=await pg.evaluate(JS);S=[S[0]+len(r[0]),S[1]+r[1],S[2]+r[2],S[3]+r[3]];print(t,'contacts',len(r[0]),'hard wall',r[1],'out',r[2],'pens',r[3],pg.errs[:1],flush=True)
            if D:print('  ','\n   '.join(map(str,r[0][:14])))
            await pg.close()
    print('TOTAL',S)
run(main)

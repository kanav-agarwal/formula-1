# pit road samples near its ends: q, track point, offset from the track centre (C), track half width, inner wall (QL), outer wall (QO), height: python tq.py ids [from:to,...]
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t);rg=sys.argv[2] if len(sys.argv)>2 else '0:40,-40:0'
        r=await pg.evaluate("rg=>__t.ev(`(()=>{const o=['QN '+QN+' EM '+PIT.EM+' XM '+PIT.XM+' L0 '+QL0+' L1 '+QL1];for(const g of '${rg}'.split(',')){let [a,b]=g.split(':').map(Number);if(a<0)a+=QN;if(b<=0)b+=QN;for(let q=a;q<b;q+=2)o.push(q+' i'+QI[q]+' C '+(isNaN(QC[q])?'-':QC[q].toFixed(1))+' h '+HWI[QI[q]].toFixed(1)+' L '+QL[q].toFixed(1)+' O '+QO[q].toFixed(1)+' own '+(+PIT.own(q))+' W '+PWI[QI[q]].toFixed(1)+' R '+PRC[QI[q]].toFixed(1))}return o.join('\\\\n')})()`)",rg)
        print('==',t);print(r);await pg.close()
run(main)

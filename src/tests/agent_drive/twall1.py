# which cars hit walls hard in the opening lap, where, and what was alongside: python twall1.py id
import sys;from h import *
JS=r"""()=>{const T=__t,E=T.ev,all=[T.car,...T.ai],o=[];const w=new Map();let tt=0;T.drive(80,{rec:()=>{tt+=1/120;for(const c of all)if(c.wall&&c.wallV>8&&(w.get(c)||-9)<tt-1){w.set(c,tt);if(o.length<40)o.push([c.code||'VER',+tt.toFixed(1),c.idx,+c.lat.toFixed(1),Math.round(c.v*3.6),+c.wallV.toFixed(0),c.pit||'',c.out?'out':'',+(c.h-T.HD[c.idx]).toFixed(1),+(c.stuck||0).toFixed(1),c.punct?'P':''].join(' '))}}});return o}"""
async def main(b):
    pg=await load(b,sys.argv[1],'race',{'gridN':21,'laps':10,'rules':'standard','stewards':True,'dmg':'light','vsc':False,'fails':False,'slot':'back','aiLevel':'mid','form':False});print('\n'.join(await pg.evaluate(JS)))
run(main)

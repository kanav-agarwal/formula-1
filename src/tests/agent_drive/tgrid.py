# "Real 2026" start position: cars on the grid against the FIA order, every circuit: python tgrid.py ids|all
import sys;from h import *
from tids import ALL
JS="""()=>__t.ev(`JSON.stringify((()=>{const d=c=>(N-c.gridI)%N,o=[car,...ai].sort((a,b)=>d(a)-d(b)).map(c=>c.code),w=GRIDORD.filter(c=>o.includes(c));return [o.join(' ')===w.join(' '),o.length,car.myGrid,o.indexOf(car.code)+1,!!REALG,o.slice(0,4).join(' '),SELS.slot.o[1][2]]})())`)"""
async def main(b):
    D=['VER','HAM','ALO','LAW','HAD','PER']
    for k,t in enumerate((ALL if sys.argv[1]=='all' else sys.argv[1]).split(',')):
        pg=await load(b,t,'race',{'gridN':9 if k%4==3 else 21,'laps':3,'slot':'real','driver':D[k%6],'form':k%5==0,'fails':False})
        r=await pg.evaluate(JS);await pg.evaluate("()=>__t.ev('restartRun()')");r2=await pg.evaluate(JS);print(t,D[k%6],r,'restart same',r==r2,pg.errs[:2],flush=True);await pg.close()
    pg=await b.new_page(viewport={'width':1280,'height':720});await pg.route('**/three.min.js',lambda r:r.fulfill(path=R+'/vend/package/build/three.min.js',content_type='application/javascript'));pg.set_default_timeout(90000)
    await pg.goto('file:///'+R+'/dbg_drive.html');await pg.wait_for_timeout(2000);await pg.click('[data-go=race]');await pg.click('#v-race .srow[data-k=slot] .sv');await pg.wait_for_timeout(600);await pg.screenshot(path=R+'/shots/grid_menu.png')
run(main)

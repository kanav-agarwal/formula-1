# race start and first 45 s on every circuit: page errors, retirements and penalties: python tstart.py ids|all
import sys;from h import *
async def main(b):
    for t in (IDS if sys.argv[1]=='all' else sys.argv[1].split(',')):
        pg=await load(b,t,'race',{'gridN':21,'laps':3,'rules':'standard','dmg':'light','form':False})
        r=await pg.evaluate("()=>{__t.drive(45,{});const a=[__t.car,...__t.ai];return [__t.rs,a.filter(c=>c.out).length,Math.round(__t.car.v*3.6),a.every(c=>isFinite(c.x+c.z+c.v)),[...__t.rcAll].reverse().filter(x=>/Penalty|Retire|Safety|Red/.test(x)).map(x=>x.slice(8,95))]}")
        print(t,r,pg.errs[:2],flush=True);await pg.close()
run(main)

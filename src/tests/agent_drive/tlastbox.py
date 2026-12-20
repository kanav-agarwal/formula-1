# What the player is told about the last chance to stop: opening message, banners, Box button and cancelling. python tlastbox.py ids
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':3,'form':False,'eng':True})
        print(t,await pg.evaluate("""()=>__t.ev(`(()=>{const out=[],r0=radio,b0=banner;radio=(x,p)=>{out.push('RADIO '+x)};banner=(a,b)=>{out.push('BANNER '+a+' | '+b)};
 raceState='race';flagOut=false;const all=[car,...ai];const lap=(n,used)=>{all.forEach(c=>{c.lap=n;c.idx=200;c.pit=null;c.box=false;c.used=new Set(used)})};
 for(const n of [1,2]){lap(n,['S']);out.push('--- lap '+(n+1)+' of 3, no stop yet, stopBy lap '+(stopBy(car)+1));onCross(car);toggleBox();out.push('box='+car.box);car.engArmed=true;if(car.box)toggleBox()}
 lap(2,['S','M']);out.push('--- final lap, already stopped');onCross(car);
 radio=r0;banner=b0;return out})()`)"""),pg.errs[:2])
        await pg.wait_for_timeout(1500);print('  opening:',await pg.evaluate("()=>__t.ev(`[RADIO&&RADIO.t,...radioQ.map(q=>q.t)]`)"));await pg.close()
run(main)

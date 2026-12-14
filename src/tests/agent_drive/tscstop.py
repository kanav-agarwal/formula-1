# Safety Car stalls: python tscstop.py ids  -> logs when most of the field crawls under a Safety Car
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':10,'form':False,'vsc':True,'fails':False,'dmg':'light'})
        await pg.evaluate("()=>__t.drive(15)")
        log=await pg.evaluate("""()=>{const T=__t,L=[];let n=0;
          for(let s=0;s<600;s++){if(s%120==5)T.ev("if(!scMode&&!redMode){raceState='race';const c=ai[(Math.random()*ai.length)|0];if(!c.out&&!c.pit){c.wallV=45;putCar(c,c.idx,(WR_[c.idx]-1.4),0);hitDamage(c,5)}}");
            T.drive(1);const r=T.ev("(()=>{const run=[car,...ai].filter(isRunning),slow=run.filter(o=>o.v<6).length;return [scMode,redMode,vscT>0,run.length,slow,SCC?+SCC.v.toFixed(1):-1,SCC&&SCC.m.visible,(scLeader()||{}).code,+((scLeader()||{}).v||0).toFixed(1),+car.v.toFixed(1)]})()");
            if(r[0]&&r[4]>r[3]*.5){n++;if(n<6)L.push([s,...r,T.ev("[car,...ai].filter(isRunning).sort((a,b)=>prog(b)-prog(a)).slice(0,6).map(o=>o.code+':'+o.v.toFixed(1)+'>'+(o.scWho?(o.scWho.code||'SC'):'-'))")])}
            if(s%60==0)L.push([s,...r])}L.push(['stalls',n]);return L}""")
        print('=====',t);[print(' ',x) for x in log];print('  errs',pg.errs[:3],flush=True);await pg.close()
run(main)

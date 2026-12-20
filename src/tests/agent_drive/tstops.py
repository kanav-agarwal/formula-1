# The second-compound rule over complete races, the same for everyone: python tstops.py ids|all [laps]
# Prints past/before (pit box against the finish line), the winner's stops, stops by lap, disqualifications, and BAD = classified without a second compound.
# Then a forced case: the player takes the flag first without a stop while unstopped rivals are still running; none of them may be classified.
import sys;from h import *
L=int(sys.argv[2]) if len(sys.argv)>2 else 3
async def main(b):
    for t in (IDS if sys.argv[1]=='all' else sys.argv[1].split(',')):
        pg=await load(b,t,'race',{'gridN':21,'laps':L,'rules':'standard','dmg':'off','fails':False,'form':False,'vsc':False,'cere':False})
        await pg.evaluate("()=>{window.__BOT=true;window.__SL={};__t.ev(`car.pref=car.pref||0;car.skill=.95;car.lane=car.lane||0;car.stopLap=-1`)}")
        for k in range(120):
            d=await pg.evaluate("()=>{const r=__t;r.drive(8,{ap:false});for(const c of [r.car,...r.ai])if(c.stops&&!(c.code in __SL))__SL[c.code]=c.lap;return r.rs==='done'}")
            if d: break
        r=await pg.evaluate("()=>__t.ev(`(()=>{const R=[...document.querySelectorAll('#resRows tr')].map(x=>x.innerText.replace(/\\\\s+/g,' ')),all=[car,...ai],bad=R.filter((x,i)=>!/^(DSQ|DNF)/.test(x)).filter(x=>all.some(c=>x.includes((c===car?ME.name:c.name).split(' · ')[0])&&c.used.size<2&&!(c.box||c.pit==='in')));const h={};for(const v of Object.values(window.__SL))h[v]=(h[v]||0)+1;return [boxPast(car)?'past':'before',raceState,'win: '+R[0],'stopped by lap '+JSON.stringify(h),'DSQ '+R.filter(x=>/^DSQ/.test(x)).length,'DNF '+R.filter(x=>/^DNF/.test(x)).length,'BAD',bad]})()`)")
        print(t,r,pg.errs[:2],flush=True)
        f=await pg.evaluate("()=>__t.ev(`(()=>{raceState='race';flagOut=true;const all=[car,...ai];all.forEach((c,k)=>{c.out=false;c.dsq=false;c.box=false;c.pit=null;c.lap=RL-1;c.finish=null;c.stops=k%2;c.used=new Set(k%2?['M','H']:['M'])});car.finish=raceT;car.lapsAt=RL;finishRace();const R=[...document.querySelectorAll('#resRows tr')].map(x=>x.innerText);return ['forced: DSQ '+R.filter(x=>/^DSQ/.test(x)).length+' of '+all.filter(c=>c.used.size<2).length+' unstopped','winner stopped: '+all.filter(c=>c.used.size>1).some(c=>R[0].includes(c.name)),car.resSt]})()`)")
        e=await pg.evaluate("()=>__t.ev(`(()=>{raceState='race';flagOut=false;const all=[car,...ai];all.forEach(c=>{c.out=false;c.dsq=false;c.box=false;c.pit=null;c.lap=0;c.finish=null;c.stops=0;c.used=new Set(['M'])});car.out=true;finishRace();const R=[...document.querySelectorAll('#resRows tr')].map(x=>x.innerText);return 'player retires on lap 1: DSQ '+R.filter(x=>/^DSQ/.test(x)).length+', DNF '+R.filter(x=>/^DNF/.test(x)).length})()`)")
        print('  ',f,e,pg.errs[:2],flush=True);await pg.close()
run(main)

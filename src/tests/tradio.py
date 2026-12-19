# Race radio over a whole race, with a stand-in voice that takes as long as a real one: pace, gaps, messages cut off or talking over each other.
# usage: tradio.py [track] [laps 3|5|10] [voice letters-per-second at rate 1]
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import newpage,setup,start,ARGS
from playwright.async_api import async_playwright
trk=sys.argv[1] if len(sys.argv)>1 else 'it-1922';laps=int(sys.argv[2]) if len(sys.argv)>2 else 5;cps=float(sys.argv[3]) if len(sys.argv)>3 else 10
JS=r"""async([maxT,cps])=>{const ev=window.__ev,sl=t=>t.replace(/\d/g,'00000').length;window.requestAnimationFrame=()=>0;const G=()=>ev('time'),Q=[],log=[];window.setTimeout=(f,ms)=>{Q.push([G()+(ms||0)/1000,f]);return 0};performance.now=()=>G()*1000;
 const ss={cur:null,speaking:false,pending:false,paused:false,getVoices:()=>[],resume(){},pause(){},cancel(){if(this.cur){log.push({cut:1,t:G()});const u=this.cur.u;this.cur=null;this.speaking=false;u.onerror&&u.onerror()}},
  speak(u){this.speaking=true;this.cur={u,e:G()+.15+sl(u.text)/(cps*u.rate)};const c=window.__t.car;log.push({t:G(),s:u.text,r:u.rate,w:u.text.split(' ').length,d:sl(u.text)/(cps*u.rate),v:Math.round(c.v*3.6),brk:ev('brakeK'),lap:c.lap+1});u.onstart&&u.onstart()}};
 Object.defineProperty(window,'speechSynthesis',{value:ss,configurable:true});
 for(let k=0;k<maxT*4;k++){for(let j=0;j<15;j++){window.__t.play(1/60);for(let i=Q.length-1;i>=0;i--)if(Q[i][0]<=G()){const f=Q[i][1];Q.splice(i,1);try{f()}catch(e){console.error(e)}}
   if(ss.cur&&G()>=ss.cur.e){const u=ss.cur.u;ss.cur=null;ss.speaking=false;u.onend&&u.onend()}}
  if(ev('raceState')==='done'&&!ss.cur&&(window.__dn=(window.__dn||0)+1)>40)break;if(k%40===0)await new Promise(r=>queueMicrotask(r))}
 return log}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b);await setup(pg,800,assist='full',voice=True,eng=True,sound=True,laps=laps,gridN=15,track=trk,cere=False)
        await start(pg,'race');L=await pg.evaluate(JS,[laps*110+60,cps]);last=None;n=cut=0;tot=0
        for e in L:
            if 'cut' in e:cut+=1;print(f"      {e['t']:6.1f} CUT OFF");continue
            g=e['t']-last if last else 0;last=e['t']+e['d'];n+=1;tot+=e['d'];print(f"L{e['lap']} {e['t']:6.1f}s gap {g:5.1f} rate {e['r']:.2f} {e['w']/e['d']*60:4.0f} wpm {e['v']:3d} km/h brk {e['brk']:.1f} | {e['s']}")
        print(f'{n} messages, {cut} cut off, {tot:.0f} s of talk in {L[-1]["t"]-L[0]["t"]:.0f} s');print([e for e in pg.errs if 'GL' not in e][:6]);await b.close()
asyncio.run(main())

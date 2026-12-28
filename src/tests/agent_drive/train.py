# whole races in the wet: python train.py ids|all wx[,wx] [laps] [engineer 0|1]   wx = wet rain storm mixed clear
# Per lap (when the leader starts it): rain, water, dry line, how many cars are on each tyre, wall touches per car and lap, cars off the road. Then median lap times, stops, results.
import sys;from h import *
L=int(sys.argv[3]) if len(sys.argv)>3 else 5;ENG=len(sys.argv)>4 and sys.argv[4]=='1'
async def one(b,t,wx):
    pg=await load(b,t,'race',{'gridN':21,'laps':L,'rules':'standard','dmg':'off','fails':False,'form':False,'vsc':False,'cere':False,'wx':wx,'eng':ENG})
    await pg.evaluate("""()=>{window.__BOT=!%s;window.__R={rows:[],laps:{},wall:0,off:0,rad:[],box:{}};if(window.__BOT)__t.ev(`car.pref=car.pref||0;car.skill=.95;car.lane=car.lane||0;car.stopLap=-1`);__t.ev(`{const r0=radio;radio=(x,p)=>{__R.rad.push([car.lap,x]);r0(x,p)}}`)}"""%('true' if ENG else 'false'))
    for k in range(260):
        d=await pg.evaluate("""()=>{const r=__t;for(let q=0;q<6;q++){r.drive(.5,{ap:%s});__t.ev("try{time+=.5;engineer(.5)}catch(e){__R.rad.push([-9,String(e)])}")}__t.ev(`(()=>{const A=[car,...ai],R=__R,l=Math.max(...A.filter(c=>!c.out).map(c=>c.lap));for(const c of A){if(c.wall)R.wall++;if(!c.out&&!c.pit&&Math.abs(c.lat)>HWI[c.idx]+.5)R.off++;const q=R.laps[c.code||'ME']=R.laps[c.code||'ME']||{};if(q.l!==c.lap){if(q.l!=null&&q.l>=1)(R.lt=R.lt||{})[c.lap-1]=((R.lt||{})[c.lap-1]||[]).concat(raceT-q.t);q.l=c.lap;q.t=raceT}}
          if(l!==R.last&&raceState==='race'){R.last=l;const h={};for(const c of A)if(!c.out)h[c.tyre]=(h[c.tyre]||0)+1;R.rows.push('L'+l+' rain '+WX.rain.toFixed(2)+' water '+WX.w.toFixed(2)+' line '+WX.line.toFixed(1)+' '+JSON.stringify(h)+' me '+car.tyre+' wall '+R.wall+' off '+R.off);R.wall=R.off=0}})()`);return r.rs==='done'}"""%('true' if ENG else 'false'))
        if d:break
    r=await pg.evaluate("()=>{const m=a=>{a=a.slice().sort((x,y)=>x-y);return +a[a.length>>1].toFixed(1)};return [__R.rows,Object.entries(__R.lt||{}).map(([k,v])=>k+':'+m(v)).join(' '),__t.ev(`raceState+' stops '+[car,...ai].map(c=>c.stops).join('')+' out '+[car,...ai].filter(c=>c.out).length`),[...document.querySelectorAll('#resRows tr')].map(x=>x.innerText.replace(/\\s+/g,' ')).filter((x,i)=>i<2||/DSQ|DNF/.test(x)),__R.rad]}")
    print('==',t,wx,*r[0],'laps '+r[1],r[2],r[3],__import__('json').dumps(await pg.evaluate("()=>__t.ev(`rcAll.map(m=>(m.text||m)).slice(0,60)`)"),ensure_ascii=True)[:900] if 'DNF' in str(r[3]) else '',*(r[4] if ENG else []),pg.errs[:3],sep='\n  ',flush=True);await pg.close()
async def main(b):
    for t in (IDS if sys.argv[1]=='all' else sys.argv[1].split(',')):
        for w in sys.argv[2].split(','):await one(b,t,w)
run(main)

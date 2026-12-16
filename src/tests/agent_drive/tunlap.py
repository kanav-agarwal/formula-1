# Safety Car with lapped cars: do they unlap themselves, and does the race restart? python tunlap.py ids
import sys;from h import *
JS=r"""()=>{const T=__t,E=T.ev;T.drive(55,{ap:true});E("(()=>{const r=[car,...ai].filter(isRunning).sort((a,b)=>prog(b)-prog(a));for(const c of r.slice(-3))c.lap-=1;for(const c of[car,...ai])c.stops=1})()");
 const low=E("(()=>[car,...ai].filter(isRunning).sort((a,b)=>prog(a)-prog(b)).slice(0,3).map(nm))()");E("callSC('test','')");const o=[];let t=0,last='';
 for(let k=0;k<330;k++){T.drive(1,{ap:true});const s=E("[scMode,scUnlap,[car,...ai].filter(c=>c.unlap).map(nm).join(',')].join('|')");if(s!==last){o.push(k+'s '+s);last=s}if(!E("scMode"))break}
 return [low,o,E("rcAll.slice(0,14).reverse()"),E("(()=>{const r=[car,...ai].filter(isRunning);const L=Math.max(...r.map(prog));return r.filter(c=>L-prog(c)>N*.8).map(nm)})()")]}"""
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':12,'laps':14,'rules':'standard','stewards':True,'dmg':'off','vsc':True,'fails':False,'form':False})
        r=await pg.evaluate(JS);print('==',t,'lapped',r[0]);print('\n'.join(r[1]));print('  '+'\n  '.join(r[2]));print('still lapped',r[3],pg.errs[:2],flush=True);await pg.close()
run(main)

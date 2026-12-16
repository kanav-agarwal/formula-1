# tyre wear in AI races against the 2026 stint data: python twear.py ids laps normal|high  (life = laps to 72% worn at the measured rate)
import sys,json,statistics as st;from h import *
JS=r"""(maxT)=>{const T=__t,all=[T.car,...T.ai],W=[],S=new Map(),C=new Map();
 for(const c of all)S.set(c,[c.lap,0,c.tyre,c.stops]);
 for(let k=0;k<maxT/2;k++){T.drive(2,{});for(const c of all){const s=S.get(c);if(c.out)continue;if(c.stops!==s[3]){S.set(c,[c.lap+1,null,c.tyre,c.stops]);(C.get(c)||C.set(c,[]).get(c)).push([c.lap,s[2]+'>'+c.tyre]);continue}
   if(c.lap>s[0]){if(s[1]!=null&&c!==T.car&&!c.pit&&T.rs==='race')W.push([s[2],c.wear-s[1],c.team]);S.set(c,[c.lap,c.wear,c.tyre,c.stops])}}
  if(T.rs==='done')break}
 return{W,stops:all.map(c=>[c.code,c.stops,(C.get(c)||[]).map(x=>x.join(' ')).join(', '),c.tyre,+c.wear.toFixed(2)]),life:T.ev('TLIFE'),mul:T.ev('wearMul()'),plan:T.ev("planText(planStrategy(SET.laps,1.15))"),rs:T.rs}}"""
async def main(b):
    laps=int(sys.argv[2])
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':laps,'stewards':False,'dmg':'off','vsc':False,'fails':False,'slot':'mid','form':False,'rules':'custom','rule2':True,'wearX':sys.argv[3]})
        s=await pg.evaluate(JS,laps*130+60);r={k:[x[1] for x in s['W'] if x[0]==k and x[1]>0] for k in 'SMH'}
        print('=====',t,s['rs'],'real life',s['life'],'mul',round(s['mul'],2),'| plan:',s['plan'])
        for k,l in zip('SMH',s['life']):
            if r[k]:print('  ',k,len(r[k]),'laps: life in game',round(.72/st.median(r[k])*s['mul'],1),'real',l)
        print('   ',json.dumps(s['stops']));print('   errs',pg.errs[:2]);await pg.close()
run(main)

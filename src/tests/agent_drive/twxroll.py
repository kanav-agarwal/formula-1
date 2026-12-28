# random weather: how often each circuit gets rain over 4000 rolled races, how it starts, and sample timetables. python twxroll.py ids
import sys;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'wx':'auto','laps':10,'traffic':'off'})
        r=await pg.evaluate("""()=>__t.ev(`(()=>{const n={clear:0,over:0,fog:0,live:0},q={rain:0,miss:0,grid:0,damp:0,later:0,heavy:0,stops:0,two:0},S=[];for(let i=0;i<4000;i++){wxReset();n[WX.a]++;if(WX.a!=='live')continue;const P=WX.plan,m=Math.max(...P.map(p=>p[1])),D=WX.D;if(m<=.05&&WX.w===0){q.miss++;continue}q.rain++;if(P[0][1]>.05)q.grid++;else if(WX.w>0)q.damp++;else q.later++;if(m>.65)q.heavy++;let c=0;for(let k=1;k<P.length;k++)if(P[k][1]>.05&&P[k-1][1]<=.05)c++;if(c>1)q.two++;if(P[P.length-1][1]<=.05&&m>.05)q.stops++;if(S.length<5){let o='';for(let k=0;k<30;k++)o+=' .:-=+*#%@'[Math.round(wxPlan(k*D/30)*9)];let f='';for(let k=0;k<30;k++)f+=' .:-=+*#%@'[Math.round(wxPlan(k*D/30,0,WX.fore)*9)];S.push('real |'+o+'|  forecast |'+f+'| start water '+WX.w.toFixed(1))}}return JSON.stringify([n,q,S,wxPct()])})()`)""")
        n,q,S,p=json.loads(r);print(t,p,n,q,*S,pg.errs[:1],sep='\n   ',flush=True);await pg.close()
run(main)

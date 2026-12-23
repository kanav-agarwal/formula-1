# the AI's racing line for every circuit: python tools/make_lines.py ids|all   (from src, after tests/agent_drive/mkdrive.py) -> lines.js
# Starts from the game's own smooth path and moves short stretches of it sideways, keeping every move that makes the lap quicker (cornering, braking and engine limits of
# the game). Run again after changing a circuit's shape, width (TWID), banking or grip scale: a line made for other numbers (key k) is ignored by the game.
import sys,os,json,re;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tests','agent_drive'))
from h import *
from tids import ALL
JS=r"""()=>__t.ev(`(()=>{const W=i=>HWI[i]-1.2,nx=new Float64Array(N),nz=new Float64Array(N);for(let i=0;i<N;i++){nx[i]=-Math.sin(HD[i]);nz[i]=Math.cos(HD[i])}
 const m=k=>(k%N+N)%N,R=Float64Array.from(RLO),V=new Float64Array(N),X=new Float64Array(N),Z=new Float64Array(N),set=i=>{X[i]=PX[i]+nx[i]*R[i];Z[i]=PZ[i]+nz[i]*R[i]};for(let i=0;i<N;i++)set(i);
 const raw=i=>{const a=m(i-1),b=m(i),c=m(i+1),ux=X[b]-X[a],uz=Z[b]-Z[a],vx=X[c]-X[b],vz=Z[c]-Z[b];return Math.atan2(ux*vz-uz*vx,ux*vx+uz*vz)/Math.max(.5,(Math.hypot(ux,uz)+Math.hypot(vx,vz))/2)};
 const VC=new Float64Array(N),lim=(k,i)=>k>.0048*GS?Math.min(VMAX,Math.sqrt((20.601*GS+BKA*Math.abs(BNK[i]))/(k-.0047088*GS))):VMAX;
 const vc=(a,b,o)=>{const n=b-a+1,r=[],s=[];for(let k=-6;k<n+6;k++)r.push(raw(a+k));for(let k=3;k<r.length-3;k++){let t=0;for(let q=-3;q<=3;q++)t+=r[k+q];s.push(Math.abs(t/7))}for(let k=0;k<n;k++){let x=0;for(let q=0;q<7;q++)x=Math.max(x,s[k+q]);o[k]=lim(x,m(a+k))}return o};
 {const o=vc(0,N-1,[]);for(let i=0;i<N;i++)VC[i]=o[i]}
 const full=()=>{V.set(VC);for(let r=0;r<2;r++)for(let i=N-1;i>=0;i--){const n=V[m(i+1)];V[i]=Math.min(V[i],Math.sqrt(n*n+2*aBrkF(n)*.85*DS))}for(let r=0;r<2;r++)for(let i=0;i<N;i++){const p=V[m(i-1)];V[i]=Math.min(V[i],Math.sqrt(p*p+2*Math.max(.5,aEngF(p))*DS))}let t=0;for(let i=0;i<N;i++)t+=Math.hypot(X[i]-X[m(i-1)],Z[i]-Z[m(i-1)])/V[i];return t};
 const t0=full();let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647,PAD=110,buf=new Float64Array(4*N);let acc=0;
 const local=(a,b,first)=>{let p=V[m(a-1)];const e=b-a;for(let k=0;k<=e;k++)buf[k]=first[k];let n=V[m(b+1)];for(let k=e;k>=0;k--){const v=Math.sqrt(n*n+2*aBrkF(n)*.85*DS);if(v<buf[k])buf[k]=v;n=buf[k]}let t=0;for(let k=0;k<=e;k++){const v=Math.sqrt(p*p+2*Math.max(.5,aEngF(p))*DS);if(v<buf[k])buf[k]=v;p=buf[k];const i=m(a+k),j=m(a+k-1);t+=Math.hypot(X[i]-X[j],Z[i]-Z[j])/p}/* leaving the stretch faster is worth something on the way to the next corner */return t-(p-V[m(b)])*.004*DS};
 const T1=performance.now();let last=t0,rounds=0;
 for(const [wd,am] of[[60,2.4],[40,1.6],[24,1.2],[60,1],[36,.7],[22,.5],[14,.35],[44,.4],[26,.25],[16,.18],[10,.1],[30,.12],[16,.07]])for(let rep=0;rep<3;rep++){rounds++;full();for(let c0=0;c0<N;c0+=Math.max(3,wd/5|0)){const c=c0+(rnd()*wd/5|0);let busy=false;for(let k=-wd;k<=wd;k+=4)if(VC[m(c+k)]<VMAX-1){busy=true;break}if(!busy)continue;
   const a=c-wd-PAD,b=c+wd+PAD,A=c-2*0-wd-8,B=c+wd+8,cur=[];for(let k=a;k<=b;k++)cur.push(VC[m(k)]);let base=local(a,b,cur);
   for(const sg of rnd()<.5?[1,-1]:[-1,1]){const old=[];for(let k=-wd;k<=wd;k++){const i=m(c+k);old.push(R[i]);const f=.5+.5*Math.cos(Math.PI*k/wd),w=W(i);R[i]=Math.max(-w,Math.min(w,R[i]+sg*am*f*(.5+rnd()*0+.5)));set(i)}
     const nv=vc(A,B,[]),tr=cur.slice();for(let k=A;k<=B;k++)tr[k-a]=nv[k-A];const t=local(a,b,tr);if(t<base-1e-5){base=t;for(let k=A;k<=B;k++)VC[m(k)]=nv[k-A];for(let k=a;k<=b;k++)cur[k-a]=tr[k-a];acc++}else for(let k=-wd;k<=wd;k++){const i=m(c+k);R[i]=old[k+wd];set(i)}}}}
 const t1=full();const q=Math.round(N/4),r=[];for(let k=0;k<q;k++){const u=k/q*N,i=Math.floor(u),f=u-i;r.push(Math.round((R[m(i)]*(1-f)+R[m(i+1)]*f)*100))}
 return JSON.stringify({t0,t1,acc,ms:Math.round(performance.now()-T1),k:LNK,r})})()`)"""
async def main(b):
    f=R+'/lines.js';D={}
    if os.path.exists(f):D={m[1]:m[2] for m in re.finditer(r'"([a-z]{2}-\d{4})":(\{.*?\})',open(f,encoding='utf-8').read())}
    part=os.environ.get('LINES_PART')
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1]).split(','):
        pg=await load(b,t);d=json.loads(await pg.evaluate(JS));print(t,'%.2f -> %.2f'%(d['t0'],d['t1']),d['acc'],'moves',d['ms'],'ms',pg.errs[:1] or '',flush=True);D[t]=json.dumps({'k':d['k'],'r':d['r']},separators=(',',':'));await pg.close()
        if part:open(R+'/shots/line_%s.json'%t,'w').write(D[t])
    if not part:write(D)
def write(D):
    open(R+'/lines.js','w',encoding='utf-8',newline='\n').write('// racing lines for the AI (tools/make_lines.py): k = what it was made for, r = cm to the right of the middle of the road, equal steps round the lap\nwindow.F1LINE={\n'+',\n'.join('"%s":%s'%(t,D[t]) for t in sorted(D))+'\n};\n')
if sys.argv[1]=='join':
    import glob;write({os.path.basename(p)[5:-5]:open(p).read() for p in glob.glob(R+'/shots/line_*.json')})
else:run(main)

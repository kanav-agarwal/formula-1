# what the map (OpenStreetMap) says stands behind the garages, against the pit building the game draws: python tpitfoot.py ids|all
import sys;from h import *
from tids import ALL
JS=r"""()=>__t.ev(`(()=>{const E=ENV,S_=SC,ins=(r,x,y)=>{let c=false;for(let i=0,j=r.length-2;i<r.length;j=i,i+=2)if((r[i+1]>y)!==(r[j+1]>y)&&x<(r[j]-r[i])*(y-r[i+1])/(r[j+1]-r[i+1])+r[i])c=!c;return c};
 const F=OUTO+.4,B=E.b.map(b=>{const r=b[3];let a=1e9,c=-1e9,d=1e9,e=-1e9;for(let k=0;k<r.length;k+=2){a=Math.min(a,r[k]);c=Math.max(c,r[k]);d=Math.min(d,r[k+1]);e=Math.max(e,r[k+1])}return[a,c,d,e]});
 let X0=1e9,X1=-1e9,Y0=1e9,Y1=-1e9;for(let q=0;q<QN;q+=4){X0=Math.min(X0,QX[q]/S_);X1=Math.max(X1,QX[q]/S_);Y0=Math.min(Y0,-QZ[q]/S_);Y1=Math.max(Y1,-QZ[q]/S_)}const NB=[];B.forEach((b,k)=>{if(b[1]>X0-60&&b[0]<X1+60&&b[3]>Y0-60&&b[2]<Y1+60)NB.push(k)});
 const at=(q,l)=>{const p=qAt(q,l),x=p[0]/S_,y=-p[1]/S_,o=[];for(const k of NB){const b=B[k];if(x>=b[0]&&x<=b[1]&&y>=b[2]&&y<=b[3]&&ins(E.b[k][3],x,y))o.push(k)}return o};
 const R={};for(let q=Math.max(0,PIT.rA-120);q<Math.min(QN,PIT.rB+120);q+=2)for(let l=F-6;l<=F+50;l+=1.5)for(const k of at(q,l)){const r=R[k]||(R[k]={q0:q,q1:q,l0:l,l1:l,n:0});r.q0=Math.min(r.q0,q);r.q1=Math.max(r.q1,q);r.l0=Math.min(r.l0,l);r.l1=Math.max(r.l1,l);r.n++}
 const o=Object.entries(R).filter(([k,r])=>r.l0<F+14&&r.n>60&&r.q1>=PIT.rA-60&&r.q0<=PIT.rB+60).sort((a,b)=>b[1].n-a[1].n).slice(0,7).map(([k,r])=>'  #'+k+' type '+E.b[k][0]+' h '+E.b[k][1]+'/'+E.b[k][2]+' m '+Math.round(r.q0*DS)+'-'+Math.round(r.q1*DS)+' depth '+(r.l0-F).toFixed(0)+'..'+(r.l1-F).toFixed(0)+' area '+Math.round(r.n*1.5*2*DS));
 return 'garages m '+Math.round(PIT.rA*DS)+'-'+Math.round(PIT.rB*DS)+' of '+Math.round(QN*DS)+' game '+JSON.stringify(window.__PB)+'\\n'+o.join('\\n')})()`)"""
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1]).split(','):
        if t=='us-2023':continue
        pg=await load(b,t);print('==',t,await pg.evaluate(JS),pg.errs[:1] or '',flush=True);await pg.close()
run(main)

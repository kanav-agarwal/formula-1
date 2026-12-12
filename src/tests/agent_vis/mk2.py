# python mk2.py -> dbg2.html in this folder; <base href="../../"> so envdata.js / env/<id>.js load from src/
import os
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');R=os.path.dirname(os.path.dirname(H))
s=open(R+'/vegas-f1.html',encoding='utf-8').read()
hook="window.__t={scene,camera,R3,SC,car,ai,SET,P,TRK,N,DS,LEN,WL_,WR_,XING,KA,PX,PZ,HD,PS,WALL,PIT_IN,PIT_OUT,ENV,get ENVTREES(){return ENVTREES},terrH:(x,z)=>terrH(x,z),nearTrack,adv(sec){for(let k=0;k<sec*120;k++){const c=car,la=Math.round((8+c.v*0.55)/2),j=(c.idx+la)%N,d=Math.atan2(PZ[j]-c.z,PX[j]-c.x);let e=d-c.h;while(e>Math.PI)e-=2*Math.PI;while(e<-Math.PI)e+=2*Math.PI;P.wheel=Math.max(-1,Math.min(1,e*6));step(1/120)}}};\n"
k=s.rindex('requestAnimationFrame(frame);\n')+len('requestAnimationFrame(frame);\n')
s=s[:k]+hook+s[k:]
s=s.replace('if(composer)composer.render();','if(window.__AER)window.__AER(camera);if(composer)composer.render();',1)
s=s.replace('<head>','<head><base href="../../">',1)
assert '<base href' in s
open(H+'/dbg2.html','w',encoding='utf-8').write(s);print('ok')

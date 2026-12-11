import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.makedirs(R+'/shots',exist_ok=True)
s=open(R+'/vegas-f1.html').read()
hook="window.__t={scene,camera,SC,car,ai,SET,P,best,TRK,N,DS,LEN,WL_,WR_,XING,ZONES,DET,turnIdx,corners,KA,PX,PZ,HD,surfAt,START_I,get rs(){return raceState},get RL(){return RL},get state(){return state},adv(sec){for(let k=0;k<sec*120;k++){const c=car,la=Math.round((8+c.v*0.55)/2),j=(c.idx+la)%N,d=Math.atan2(PZ[j]-c.z,PX[j]-c.x);let e=d-c.h;while(e>Math.PI)e-=2*Math.PI;while(e<-Math.PI)e+=2*Math.PI;P.wheel=Math.max(-1,Math.min(1,e*(window.__G||6)));step(1/120)}}};\n"
k=s.rindex('requestAnimationFrame(frame);\n')+len('requestAnimationFrame(frame);\n')
s2=s[:k]+hook+s[k:]
assert 'if(composer)composer.render();' in s2
s2=s2.replace('if(composer)composer.render();','if(window.__AER)window.__AER(camera);if(composer)composer.render();',1)
open(R+'/dbg3.html','w').write(s2)

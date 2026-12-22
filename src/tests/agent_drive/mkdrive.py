import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\','/')
s=open(R+'/vegas-f1.html',encoding='utf-8').read()
hook=r"""
window.__t={ev:s=>eval(s),scene,camera,car,ai,SET,P,K,best,TRK,N,DS,LEN,HW,WALL,WL_,WR_,XING,PAV,GRS,OUTS,KA,KS,PX,PZ,HD,VP,VL,VF,surfAt,START_I,PIT_IN,PIT_OUT,PIT_BOX,PIT_LAT,PS,turnIdx,TLAB,corners,phys,step,assistBrake,gripOf,timing,
 get rs(){return raceState},get state(){return state},get B(){return B},get lapValid(){return lapValid},get lapOn(){return lapOn},get lapT(){return lapT},get laps(){return laps},get time(){return time},get rcAll(){return rcAll},
 // drive: steps physics + timing at 120Hz with a controllable autopilot; ap(c) returns wheel; rec(fn) called every step
 drive(sec,opt){opt=opt||{};const out=[];const G=opt.G||6;for(let k=0;k<sec*120;k++){const c=car;
   if(opt.ap!==false){const la=Math.round((8+c.v*0.55)/2),j=(c.idx+la)%N;const off=opt.line?opt.line(c,j):0;const tx=PX[j]-Math.sin(HD[j])*off,tz=PZ[j]+Math.cos(HD[j])*off;const d=Math.atan2(tz-c.z,tx-c.x);let e=d-c.h;while(e>Math.PI)e-=2*Math.PI;while(e<-Math.PI)e+=2*Math.PI;const w=Math.max(-1,Math.min(1,e*G));if(opt.keys){K.ArrowRight=opt.keyOn(w,1);K.ArrowLeft=opt.keyOn(w,-1)}else P.wheel=Math.sign(w)*Math.pow(Math.abs(w),1/1.4)}
   if(opt.ctl)opt.ctl(c,k/120);
   const v0=c.v,h0=c.h;time+=1/120;step(1/120);timing(1/120);if(B){B.t-=1/120;if(B.t<=0)B=null}
   if(opt.rec)opt.rec(c,v0,h0,k/120,out)}
  return out}};
"""
k=s.rindex('requestAnimationFrame(frame);\n')+len('requestAnimationFrame(frame);\n')
s2=s[:k]+hook+s[k:]
# freeze render-loop physics so only our drive() advances the sim
s2=s2.replace("if(state==='play'){recentre(dt);","if(state==='play'&&!window.__FREEZE){recentre(dt);",1)
# frozen pages draw nothing either (software rendering is most of a test's time); window.__DRAW=true for tests that take pictures
s2=s2.replace("function frame(now){","function frame(now){if(window.__FREEZE&&!window.__DRAW){last=now;requestAnimationFrame(frame);return}",1);assert "__DRAW" in s2
# window.__BOT: the player's car is driven by the AI (for audits of real racing contact)
s2=s2.replace("phys(car,thr,brk,st,dt,!!(K.Shift","if(window.__BOT&&!car.pit&&!car.out)aiDrive(car,dt);else phys(car,thr,brk,st,dt,!!(K.Shift",1)
assert "window.__BOT" in s2
assert "window.__FREEZE" in s2
open(R+'/dbg_drive.html','w',encoding='utf-8').write(s2)
print('ok')

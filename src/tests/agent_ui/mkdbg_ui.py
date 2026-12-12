import os;R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\','/')
s=open(R+'/vegas-f1.html',encoding='utf-8').read()
hook=r"""window.__ev=s=>eval(s);window.__t={car,ai,SET,TRK,get rs(){return raceState},get state(){return state},
ap(){const c=car,la=Math.round((8+c.v*0.55)/2),j=(c.idx+la)%N,d=Math.atan2(PZ[j]-c.z,PX[j]-c.x);let e=d-c.h;while(e>Math.PI)e-=2*Math.PI;while(e<-Math.PI)e+=2*Math.PI;P.wheel=Math.max(-1,Math.min(1,e*(window.__G||6)))},
play(sec,fdt){fdt=fdt||1/60;const banners=[];let lastB=null;for(let f=0;f<sec/fdt;f++){time+=fdt;if(state!=='play')break;try{engineer(fdt)}catch(e){console.error(e)}radioTick(fdt);for(let k=0;k<2;k++){if(window.__AP!==false)this.ap();step(fdt/2)}timing(fdt);if(B&&B!==lastB){banners.push([+time.toFixed(2),B.a||B.t1||JSON.stringify(B).slice(0,120)]);lastB=B}if(B){B.t-=fdt;if(B.t<=0)B=null}}return banners}};
"""
k=s.rindex('requestAnimationFrame(frame);\n')+len('requestAnimationFrame(frame);\n')
s2=s[:k]+hook+s[k:]
open(R+'/dbg_ui.html','w',encoding='utf-8').write(s2)
print('ok')

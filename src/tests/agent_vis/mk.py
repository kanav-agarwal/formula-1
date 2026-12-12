# python mk.py [env_id,env_id]  -> dbg.html (debug hooks; optional inline OSM env from cache/env)
import os,sys,json
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');R=os.path.dirname(os.path.dirname(H))
s=open(R+'/vegas-f1.html',encoding='utf-8').read()
hook="window.__t={scene,camera,SC,car,ai,SET,P,TRK,N,DS,LEN,WL_,WR_,XING,KA,PX,PZ,HD,PS,WALL,PIT_IN,PIT_OUT,terrH:(x,z)=>terrH(x,z),adv(sec){for(let k=0;k<sec*120;k++){const c=car,la=Math.round((8+c.v*0.55)/2),j=(c.idx+la)%N,d=Math.atan2(PZ[j]-c.z,PX[j]-c.x);let e=d-c.h;while(e>Math.PI)e-=2*Math.PI;while(e<-Math.PI)e+=2*Math.PI;P.wheel=Math.max(-1,Math.min(1,e*6));step(1/120)}}};\n"
k=s.rindex('requestAnimationFrame(frame);\n')+len('requestAnimationFrame(frame);\n')
s=s[:k]+hook+s[k:]
s=s.replace('if(composer)composer.render();','if(window.__AER)window.__AER(camera);if(composer)composer.render();',1)
s=s.replace('else renderer.render(scene,camera)','else{if(window.__AER)window.__AER(camera);renderer.render(scene,camera)}',1) if 'else renderer.render(scene,camera)' in s else s
for f in ['postfx.js','texb64.js','tracks.js']:s=s.replace('<script src="%s">'%f,'<script src="../../%s">'%f)
env={}
if len(sys.argv)>1:
    for i in sys.argv[1].split(','):env[i]=json.load(open(R+'/cache/env/%s.json'%i))
s=s.replace('<script src="envdata.js"></script>','<script>window.F1ENV=%s;</script>'%json.dumps(env,separators=(',',':')))
open(H+'/'+(sys.argv[2] if len(sys.argv)>2 else 'dbg.html'),'w',encoding='utf-8').write(s);print('ok',list(env))

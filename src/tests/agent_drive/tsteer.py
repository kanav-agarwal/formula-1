# steering by keyboard: python tsteer.py ids [page]  a bot that only taps the arrow keys drives with auto pedals; also logs one 0.25 s tap at 200 km/h
import sys;from h import *
import h
JS=r"""()=>{const T=__t,o={},K=T.K;let hold=0;const run=(s,rec)=>T.drive(s,{keys:1,rec,keyOn:(w,d)=>{const c=T.car,cur=c.steer||0;return d*(w-cur)>.12&&d*w>.06||(d*(w-cur)>.3)}});
 let sl=0,off=0,wall=0,n=0,jerk=0,py=0,pd=0;run(165,(c,v0,h0)=>{let dh=c.h-h0;while(dh>3)dh-=6.2832;while(dh<-3)dh+=6.2832;const y=dh*120;if(c.v>20){jerk+=Math.abs(y-py)*120;n++}py=y;if(c.slide>.05)sl++;if(Math.abs(c.lat)>T.HW+1)off++;if(c.wall)wall++});
 o.laps=T.laps.map(l=>+l.t.toFixed(2)+(l.valid?'':'x'));o.slide=+(sl/120).toFixed(1);o.off=+(off/120).toFixed(1);o.wall=+(wall/120).toFixed(1);o.yawJerk=+(jerk/n).toFixed(2);
 const c=T.car,i=T.START_I;K.ArrowLeft=K.ArrowRight=false;c.x=T.PX[i];c.z=T.PZ[i];c.h=T.HD[i];c.idx=c.prev=i;c.lat=0;c.v=55;c.steer=0;c.stL=0;const tap=[];let t=0;const h1=c.h;T.drive(.9,{ap:false,ctl:(c,t)=>{K.ArrowRight=t<.25},rec:(c,v,h,t)=>{if(Math.round(t*120)%12===0)tap.push(+((c.h-h1)*57.3).toFixed(1))}});K.ArrowRight=false;o.tapDeg=tap;return o}"""
async def main(b):
    for t in (IDS if sys.argv[1]=='all' else sys.argv[1].split(',')):
        if len(sys.argv)>2:
            import playwright;R0=sys.argv[2]
            orig=b.new_page
            async def np(**k):
                p=await orig(**k);g=p.goto
                p.goto=lambda u,**q:g(u.replace('dbg_drive.html',R0),**q);return p
            class B:new_page=staticmethod(np)
            pg=await load(B,t,'practice',{'steer':'keys'})
        else:pg=await load(b,t,'practice',{'steer':'keys'})
        print(t,'old' if len(sys.argv)>2 else 'new',json.dumps(await pg.evaluate(JS)),pg.errs[:1] or '',flush=True);await pg.close()
run(main)

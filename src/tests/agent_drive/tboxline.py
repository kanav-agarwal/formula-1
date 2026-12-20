# where each team's pit box is against the finish line (metres, + = past the line): tboxline.py ids|all
import sys;from h import *
async def main(b):
    for t in (IDS if sys.argv[1]=='all' else sys.argv[1].split(',')):
        pg=await load(b,t,'race',{'gridN':21,'laps':3,'form':False})
        r=await pg.evaluate("()=>__t.ev(`(()=>{const s=i=>Math.round((i>N/2?i-N:i)*DS),b=[car,...ai].map(c=>s(c.boxAt));return {entry:s(PE0),boxes:[Math.min(...b),Math.max(...b)],past:b.filter(x=>x>=0).length,me:b[0]}})()`)")
        print(t,r,pg.errs[:1],flush=True);await pg.close()
run(main)

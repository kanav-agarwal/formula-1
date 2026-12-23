# a picture of the racing line over the road, with its speed (red slow, green fast): python tlinepic.py id   -> shots/line_<id>.png
import sys,json;from h import *
from PIL import Image,ImageDraw
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t);d=json.loads(await pg.evaluate("()=>__t.ev('JSON.stringify([[...PX],[...PZ],[...HD],[...HWI],[...RLO],[...VPR],[...turnIdx],TLAB])')"));await pg.close();X,Z,H,W,L,V,T,TL=d;import math
        x0,x1,z0,z1=min(X)-25,max(X)+25,min(Z)-25,max(Z)+25;s=min(1900/(x1-x0),1400/(z1-z0));im=Image.new('RGB',(int((x1-x0)*s),int((z1-z0)*s)),(245,245,245));g=ImageDraw.Draw(im);n=len(X)
        P=lambda i,o:((X[i%n]-math.sin(H[i%n])*o-x0)*s,(Z[i%n]+math.cos(H[i%n])*o-z0)*s)
        for i in range(n):g.polygon([P(i,-W[i]),P(i,W[i]),P(i+1,W[(i+1)%n]),P(i+1,-W[(i+1)%n])],fill=(205,205,210))
        for i in range(n):f=min(1,max(0,(V[i]-15)/70));g.line([P(i,L[i]),P(i+1,L[(i+1)%n])],fill=(int(230*(1-f)),int(170*f),40),width=3)
        for i,l in zip(T,TL):g.text(P(i,W[i]+12),l,fill=(0,0,160))
        im.save(R+'/shots/line_%s.png'%t)
run(main)

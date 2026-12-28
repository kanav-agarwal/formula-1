# The home-screen icons: python tools/make_icons.py -> icons/icon-f1-192.png, icon-f1-512.png, apple-touch-icon-f1.png (180).
# The letters are our own slanted shapes. Everything important stays inside the centre 80%, as Android may cut the corners off.
import os
from PIL import Image,ImageDraw,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));S=2048;K=.24  # K: how far the letters lean
def P(d,pts,f):d.polygon([((x+(512-y)*K)*2,y*2) for x,y in pts],fill=f)    # drawn upright on a 1024 grid, then slanted about the middle
bg=Image.new('RGB',(S,S));px=ImageDraw.Draw(bg)
for y in range(S):
    t=y/S;px.line([(0,y),(S,y)],fill=(int(30-23*t),int(14-6*t),int(62-36*t)))
g=Image.new('L',(S,S),0);ImageDraw.Draw(g).ellipse((900,1000,2500,2500),fill=105);bg.paste('#ff2e88',(0,0),g.filter(ImageFilter.GaussianBlur(330)))
d=ImageDraw.Draw(bg)
T,B,X=262,634,-16
def Q(pts,f):P(d,[(512+(x-510)*.9+X,y) for x,y in pts],f)
t=100;m=(T+B)//2-6
Q([(204,T),(590,T),(590,T+t),(328,T+t),(328,m-2),(540,m-2),(540,m+t-4),(328,m+t-4),(328,B),(204,B)],'#ffffff')   # F
Q([(642,T),(818,T),(818,B),(692,B),(692,T+112),(642,T+112)],'#ff2e88')                                          # 1
glow=Image.new('L',(S,S),0);gd=ImageDraw.Draw(glow);L=[(512+(i-2)*100,752) for i in range(5)]                    # the five start lights
for x,y in L:gd.ellipse(((x-44)*2,(y-44)*2,(x+44)*2,(y+44)*2),fill=170)
bg.paste('#ff1e2e',(0,0),glow.filter(ImageFilter.GaussianBlur(38)));d=ImageDraw.Draw(bg)
for x,y in L:d.ellipse(((x-37)*2,(y-37)*2,(x+37)*2,(y+37)*2),fill='#ff2438')
hi=Image.new('L',(S,S),0);gd=ImageDraw.Draw(hi)
for x,y in L:gd.ellipse(((x-22)*2,(y-26)*2,(x+8)*2,(y+4)*2),fill=170)
bg.paste('#ffb0b0',(0,0),hi.filter(ImageFilter.GaussianBlur(14)))
os.makedirs(R+'/icons',exist_ok=True)
for n,f in ((192,'icon-f1-192'),(512,'icon-f1-512'),(180,'apple-touch-icon-f1')):bg.resize((n,n),Image.LANCZOS).save(f'{R}/icons/{f}.png',optimize=True)

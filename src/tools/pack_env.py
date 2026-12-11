# Bundle every fetched circuit environment (src/cache/env/*.json) into envdata.js for the game
import json,glob,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # folder that holds vegas-f1.html, tracks.js, vend/, fnt/, dist/
D={os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(R+'/cache/env/*.json'))}
open(R+'/envdata.js','w').write('// Surroundings from OpenStreetMap (ODbL, (c) OpenStreetMap contributors) and SRTM elevation via OpenTopoData\nwindow.F1ENV='+json.dumps(D,separators=(',',':'))+';\n')
print(len(D),'circuits',os.path.getsize(R+'/envdata.js')//1024,'KB')

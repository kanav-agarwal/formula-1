# Bundle every fetched circuit environment (/home/claude/env/*.json) into envdata.js for the game
import json,glob,os
D={os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob('/home/claude/env/*.json'))}
open('/home/claude/envdata.js','w').write('// Surroundings from OpenStreetMap (ODbL, (c) OpenStreetMap contributors) and SRTM elevation via OpenTopoData\nwindow.F1ENV='+json.dumps(D,separators=(',',':'))+';\n')
print(len(D),'circuits',os.path.getsize('/home/claude/envdata.js')//1024,'KB')

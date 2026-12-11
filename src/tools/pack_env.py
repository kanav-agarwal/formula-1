# Bundle every fetched circuit environment (src/cache/env/*.json) into one small file per circuit, src/env/<id>.js,
# and write envdata.js: a tiny loader that pulls in only the current circuit's file (they total several MB).
# The game reads window.F1ENV[id]; a circuit whose file is missing or fails to load falls back to generic scenery.
import json,glob,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # folder that holds vegas-f1.html, tracks.js, vend/, fnt/, dist/
os.makedirs(R+'/env',exist_ok=True)
for f in glob.glob(R+'/env/*.js'):os.remove(f)
ids=[];tot=0
for f in sorted(glob.glob(R+'/cache/env/*.json')):
    id=os.path.basename(f)[:-5];d=json.load(open(f))
    s='// Surroundings from OpenStreetMap (ODbL, (c) OpenStreetMap contributors) and SRTM elevation via OpenTopoData\n(window.F1ENV=window.F1ENV||{})['+json.dumps(id)+']='+json.dumps(d,separators=(',',':'))+';\n'
    open(f'{R}/env/{id}.js','w').write(s);ids.append(id);tot+=len(s)
open(R+'/envdata.js','w').write('''// Loads the current circuit's real surroundings (env/<id>.js, written by tools/pack_env.py) before the game starts.
window.F1ENV=window.F1ENV||{};window.F1ENV_IDS=%s;
(function(){var id='us-2023';try{id=JSON.parse(localStorage.getItem('lvf1set')||'{}').track||id}catch(e){}
try{var h=new URLSearchParams(location.hash.slice(1));if(h.get('trk'))id=h.get('trk')}catch(e){}
if(window.F1ENV_IDS.indexOf(id)>=0)document.write('<script src="env/'+id+'.js"><\\/script>')})();
'''%json.dumps(ids))
print(len(ids),'circuits',tot//1024,'KB in env/')

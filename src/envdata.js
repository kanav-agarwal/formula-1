// Loads the current circuit's real surroundings (env/<id>.js, written by tools/pack_env.py) before the game starts.
window.F1ENV=window.F1ENV||{};window.F1ENV_IDS=["ae-2009", "at-1969", "au-1953", "az-2016", "be-1925", "bh-2002", "br-1940", "ca-1978", "cn-2004", "es-1991", "es-2026", "gb-1948", "hu-1986", "it-1922", "jp-1962", "mc-1929", "mx-1962", "nl-1948", "qa-2004", "sa-2021", "sg-2008", "us-2012", "us-2022"];
(function(){var id='us-2023';try{id=JSON.parse(localStorage.getItem('lvf1set')||'{}').track||id}catch(e){}
try{var h=new URLSearchParams(location.hash.slice(1));if(h.get('trk'))id=h.get('trk')}catch(e){}
if(window.F1ENV_IDS.indexOf(id)>=0)document.write('<script src="env/'+id+'.js"><\/script>')})();

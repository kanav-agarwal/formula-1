# The game is drawn inside <body>, which is turned on its side on an upright phone (see "always landscape" in vegas-f1.html).
# CSS that asks for the size of the screen would get the upright one, so it has to ask <body> (a size container) instead.
# Run after adding or merging CSS; it changes only the game's <style> block and can be run any number of times.
#   python tools/landcss.py [file]
import re,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def conv(css):
    css=re.sub(r'(?<![\w#.-])(-?(?:\d+\.?\d*|\.\d+))[sld]?v(w|h|min|max)\b',r'\1cq\2',css)
    css=re.sub(r'@media\s*(?=\()(?![^{]*(?:prefers-|pointer|hover))(?=[^{]*(?:width|height|aspect-ratio|orientation))','@container ',css)
    for a,v in(('top','--st'),('right','--sr'),('bottom','--sb'),('left','--sl')):
        css=re.sub(r'env\(\s*safe-area-inset-'+a+r'\s*(?:,\s*0(?:px)?\s*)?\)(?!/\*raw\*/)','var('+v+')',css)
    return css
if __name__=='__main__':
    p=sys.argv[1] if len(sys.argv)>1 else R+'/vegas-f1.html'
    s=open(p,encoding='utf-8',newline='').read();i=s.index('<style>');j=s.index('</style>',i)
    c=s[i:j];n=conv(c);print('changed' if n!=c else 'nothing to change')
    if n!=c:open(p,'w',encoding='utf-8',newline='').write(s[:i]+n+s[j:])

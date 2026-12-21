# updates reach players: python tupdate.py [old_index old_sw]. Serves dist/ as version A, then B, through a real service worker.
import sys,threading,http.server,re,json;from h import *
D=R+'/dist';page=open(D+'/index.html',encoding='utf8').read().replace("location.protocol==='https:'","true");sw=open(D+'/sw.js',encoding='utf8').read()
V=re.search(r"vegas-f1-(\d+)",sw)[1];S={'v':'A','slow':0,'n':0}
OLD=[open(f,encoding='utf8').read() for f in sys.argv[1:3]] if len(sys.argv)>2 else None
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        import time
        u=s.path.split('?')[0];v=S['v'];nv={'A':V,'B':'20990101000000','C':'20990202000000'}.get(v)
        if u in('/','/index.html'):
            time.sleep(S['slow']);b=(OLD[0].replace("location.protocol==='https:'","true") if v=='old' else page.replace(V,nv)).replace('<head>','<head><script>window.PV="%s"</script>'%v,1).encode();t='text/html; charset=utf-8'
        elif u=='/sw.js':b=(OLD[1] if v=='old' else sw.replace(V,nv)).encode();t='application/javascript'
        elif u.startswith('/env/'):s.send_error(404);return
        else:
            try:b=open(D+u,'rb').read()
            except OSError:s.send_error(404);return
            t='application/octet-stream'
        s.send_response(200);s.send_header('Content-Type',t);s.send_header('Cache-Control','max-age=600');s.send_header('Content-Length',str(len(b)));s.end_headers()
        try:s.wfile.write(b)
        except OSError:pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U='http://localhost:%d/'%srv.server_port
async def main(b):
    async def fresh(c,label):
        p=await c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)));await p.goto(U,timeout=90000);r=await p.evaluate('PV');print(label,r,errs);await p.wait_for_timeout(3500);return p
    if OLD:
        S['v']='old';c=await b.new_context();p=await fresh(c,'old build, open 1:');await p.close();S['v']='A'
        for k in(1,2):p=await fresh(c,f'after this update, open {k}:');await p.close()
        await c.close()
    S['v']='A';c=await b.new_context();p=await fresh(c,'install:');await p.close();S['v']='B';p=await fresh(c,'next update, first open (want B):')
    S['v']='C';await p.evaluate("state='play';document.dispatchEvent(new Event('visibilitychange'))");await p.wait_for_timeout(7000);print('mid-race, stays (want B):',await p.evaluate('PV'))
    await p.evaluate("state='start'");await p.wait_for_timeout(9000);print('back at the menu (want C):',await p.evaluate('PV'));await p.close()
    S['slow']=9;p=await c.new_page();import time;t=time.time();await p.goto(U,wait_until='commit',timeout=60000);print('slow network: opened after %.1f s'%(time.time()-t));await p.close();S['slow']=0
    srv.shutdown();srv.server_close();p=await c.new_page();await p.goto(U,timeout=60000);print('server gone, opens from cache:',await p.evaluate('PV'));await c.close()
run(main)

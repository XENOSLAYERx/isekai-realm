#!/usr/bin/env python3
# usage: bdsrun.py <instance> <seconds> <world> <bp dirs comma> <rp dirs comma> [--until TEXT] [--seed S] [--port P] [--cmd "a;b"] [--keep] [--exp]
import sys,os,shutil,subprocess,json,time,threading,argparse
R=os.environ.get('ISK_SCRATCH') or sys.exit('set ISK_SCRATCH to a folder holding bds/ and level_template.dat')
ap=argparse.ArgumentParser();ap.add_argument('inst');ap.add_argument('secs',type=float);ap.add_argument('--bp',default='');ap.add_argument('--rp',default='')
ap.add_argument('--until');ap.add_argument('--seed',default='7');ap.add_argument('--port',type=int,default=19140);ap.add_argument('--cmd',action='append',default=[]);ap.add_argument('--keep',action='store_true');ap.add_argument('--flat',action='store_true');ap.add_argument('--view',default='6');ap.add_argument('--quiet',action='store_true')
ap.add_argument('--gt',action='store_true');a=ap.parse_args()
D=f'{R}/inst/{a.inst}'
if not os.path.exists(D):
    os.makedirs(D)
    for f in os.listdir(R+'/bds'):
        if f=='bds.zip' or f=='worlds':continue
        s=f'{R}/bds/{f}'
        if f in('config','allowlist.json','permissions.json'): (shutil.copytree if os.path.isdir(s) else shutil.copy)(s,f'{D}/{f}')
        elif f in('server.properties',):shutil.copy(s,f'{D}/{f}')
        else: os.symlink(s,f'{D}/{f}')
    # dev packs need real dirs
W=f'{D}/worlds/w'
if not a.keep: shutil.rmtree(D+'/worlds',ignore_errors=True)
os.makedirs(W,exist_ok=True)
props=dict(l.split('=',1) for l in open(R+'/bds/server.properties').read().splitlines() if '=' in l and not l.startswith('#'))
props.update({'online-mode':'false','allow-list':'false','allow-cheats':'true','content-log-console-output-enabled':'true','content-log-file-enabled':'false','content-log-level':'info','level-name':'w','level-seed':a.seed,'server-port':str(a.port),'server-portv6':str(a.port+1),'view-distance':a.view,'tick-distance':'4','texturepack-required':'false','enable-lan-visibility':'false','difficulty':'normal','player-idle-timeout':'0'})
open(D+'/server.properties','w').write('\n'.join(f'{k}={v}' for k,v in props.items()))
os.makedirs(D+'/config/default',exist_ok=True)
json.dump({"allowed_modules":["@minecraft/server-gametest","@minecraft/server","@minecraft/server-ui","@minecraft/server-admin","@minecraft/common","@minecraft/server-net"]},open(D+'/config/default/permissions.json','w'))
for kind,src in(('behavior',a.bp),('resource',a.rp)):
    L=[]
    shutil.rmtree(f'{W}/{kind}_packs',ignore_errors=True)
    for i,p in enumerate(x for x in src.split(',') if x):
        shutil.copytree(p,f'{W}/{kind}_packs/p{i}')
        h=json.load(open(p+'/manifest.json'))['header'];L.append({'pack_id':h['uuid'],'version':h['version']})
    json.dump(L,open(f'{W}/world_{kind}_packs.json','w'))
if not a.keep:
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import nbt,struct
    b=open(R+'/level_template.dat','rb').read();r=nbt.loads(b[8:])
    r['RandomSeed']=nbt.L(int(a.seed));r['SpawnY']=nbt.I(32767)
    if a.gt:r['experiments']={'gametest':nbt.B(1),'experiments_ever_used':nbt.B(1),'saved_with_toggled_experiments':nbt.B(1)}
    if a.flat:r['Generator']=nbt.I(2)
    o=nbt.dumps(r);open(W+'/level.dat','wb').write(b[:4]+struct.pack('<i',len(o))+o)
P=subprocess.Popen(['./bedrock_server'],cwd=D,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',env={**os.environ,'LD_LIBRARY_PATH':'.'})
log=open(D+'/out.log','w');done=threading.Event();started=threading.Event()
def rd():
    for l in P.stdout:
        log.write(l);log.flush()
        if 'Server started' in l:started.set()
        if a.until and a.until in l or 'experiment is not enabled' in l or 'ran with error' in l:done.set()
    done.set()
threading.Thread(target=rd,daemon=True).start()
started.wait(60)
for c in a.cmd:
    for x in c.split(';'):P.stdin.write(x+'\n');P.stdin.flush();time.sleep(.3)
done.wait(a.secs);time.sleep(.5)
try:P.stdin.write('stop\n');P.stdin.flush();P.wait(15)
except Exception:P.kill()
if not a.quiet:print(''.join(l for l in open(D+'/out.log') if 'server.properties:' not in l and 'INFO] ' not in l or 'Scripting' in l or 'Pack Stack' in l)[-9000:])

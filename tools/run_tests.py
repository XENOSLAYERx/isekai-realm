#!/usr/bin/env python3
"""Runs in-game test groups on real Bedrock Dedicated Servers, in parallel.  usage: run_tests.py group [group...]   (needs BDS prepared, see docs/DEVELOPMENT.md)"""
import sys, os, shutil, json, subprocess, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.environ.get('ISK_SCRATCH') or sys.exit('set ISK_SCRATCH, see docs/DEVELOPMENT.md')
def one(i, g):
    name, _, arg = g.partition(':'); d = f'{S}/tb/{g.replace(":", "_").replace("/", "_")}'; shutil.rmtree(d, ignore_errors=True); shutil.copytree(R+'/behavior_pack', d); shutil.copytree(R+'/tests/suite', d+'/scripts/tests')
    m = json.load(open(d+'/manifest.json')); m['dependencies'].append({'module_name': '@minecraft/server-gametest', 'version': '1.0.0-beta'}); json.dump(m, open(d+'/manifest.json', 'w'))
    a, _, b = arg.partition('/'); call = f'T.default({a},{b})()' if arg else 'T.default()'
    open(d+'/scripts/main.js', 'a').write(f'\nimport * as T from "./tests/{name}.js";\nworld.afterEvents.worldLoad.subscribe(() => system.runTimeout(() => {{ {call}.catch(e => console.warn("T FAIL group threw " + e + e.stack)).finally(() => console.warn("T END")); }}, 20));\n')
    flat = [] if name in ('world', 'wgen', 'probe', 'origin', 'people', 'story', 'persist') else ['--flat']; port = 19200+i*4; keep = ['--keep'] if name == 'persist' and arg.startswith('1') else []
    inst = 't_persist' if name == 'persist' else 't_'+g.replace(':', '_').replace('/', '_'); subprocess.run([sys.executable, R+'/tools/bdsrun.py', inst, os.environ.get('SECS', '100'), '--bp', d, '--rp', R+'/resource_pack', '--gt', '--port', str(port), '--until', 'T END', *flat, *keep], capture_output=True, text=True); out = open(f'{S}/inst/{inst}/out.log').read()
    L = [l.split('] ', 1)[-1].replace('[Scripting] ', '') if '[Scripting]' in l else l for l in out.splitlines()]; return g, [l for l in L if l.startswith('T ') or 'ERROR' in l or '[isekai]' in l and 'ready' not in l or 'WARN' in l and 'Scripting' not in l and 'iron_nugget' not in l and 'Recipes' not in l], 'T END' in out
if __name__ == '__main__':
    G = sys.argv[1:]; v = os.environ.get('V')
    with cf.ThreadPoolExecutor(4) as ex:
        for g, L, end in ex.map(lambda a: one(*a), enumerate(G)):
            print(f'=== {g}', '' if end else 'DID NOT FINISH'); print('\n'.join(l[:700] for l in L if v or not l.startswith('T ok')))

import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP, RP = ROOT + '/behavior_pack', ROOT + '/resource_pack'
NS = 'isekai'

def wj(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f: json.dump(obj, f, separators=(',', ':') if len(json.dumps(obj)) > 60000 else None, indent=None if len(json.dumps(obj)) > 60000 else 1)

def wt(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(s)

def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)

def hexc(h):
    h = h.lstrip('#'); h = ''.join(c*2 for c in h) if len(h) == 3 else h; return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def mix(a, b, t): return tuple(int(round(a[i] + (b[i]-a[i])*t)) for i in range(3))
def shade(c, f): return tuple(max(0, min(255, int(round(x*f)))) for x in c[:3])

def noise(w, h, cell, rng, octaves=3, wrap=True):
    """Tileable value noise in [0,1]."""
    out = np.zeros((h, w)); amp = 1.; tot = 0.
    for o in range(octaves):
        c = max(1, int(cell / 2**o)); gw, gh = max(1, w//c), max(1, h//c)
        g = rng.random((gh, gw)); ys = np.arange(h)/h*gh; xs = np.arange(w)/w*gw
        y0 = ys.astype(int) % gh; x0 = xs.astype(int) % gw; y1 = (y0+1) % gh; x1 = (x0+1) % gw
        fy = (ys % 1)[:, None]; fx = (xs % 1)[None, :]; fy = fy*fy*(3-2*fy); fx = fx*fx*(3-2*fx)
        out += amp*((g[y0][:, x0]*(1-fx)+g[y0][:, x1]*fx)*(1-fy)+(g[y1][:, x0]*(1-fx)+g[y1][:, x1]*fx)*fy)
        tot += amp; amp *= .5
    return out/tot

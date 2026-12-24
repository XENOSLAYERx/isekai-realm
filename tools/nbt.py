"""Minimal little-endian NBT reader/writer (Bedrock level.dat / .mcstructure)."""
import struct
class B(int): t = 1
class S(int): t = 2
class I(int): t = 3
class L(int): t = 4
class F(float): t = 5
class D(float): t = 6
class IntList(list): """Fast-path TAG_List of TAG_Int."""

def _tag(v):
    if isinstance(v, bool): return 1
    if hasattr(v, 't'): return v.t
    if isinstance(v, int): return 3
    if isinstance(v, float): return 5
    if isinstance(v, str): return 8
    if isinstance(v, (bytes, bytearray)): return 7
    if isinstance(v, list): return 9
    if isinstance(v, dict): return 10
    raise TypeError(type(v))

def _str(s):
    b = s.encode(); return struct.pack('<H', len(b)) + b

def _pay(v, out):
    t = _tag(v)
    if t == 1: out.append(struct.pack('<b', int(v)))
    elif t == 2: out.append(struct.pack('<h', v))
    elif t == 3: out.append(struct.pack('<i', v))
    elif t == 4: out.append(struct.pack('<q', v))
    elif t == 5: out.append(struct.pack('<f', v))
    elif t == 6: out.append(struct.pack('<d', v))
    elif t == 7: out.append(struct.pack('<i', len(v)) + bytes(v))
    elif t == 8: out.append(_str(v))
    elif t == 9:
        if isinstance(v, IntList):
            out.append(struct.pack(f'<Bi{len(v)}i', 3, len(v), *v)); return
        et = _tag(v[0]) if v else 0
        out.append(struct.pack('<Bi', et, len(v)))
        for x in v: _pay(x, out)
    elif t == 10:
        for k, x in v.items():
            out.append(struct.pack('<B', _tag(x)) + _str(k)); _pay(x, out)
        out.append(b'\0')

def dumps(root, name=''):
    out = [b'\x0a' + _str(name)]; _pay(root, out); return b''.join(out)

def loads(b):
    p = 0
    def rd(fmt):
        nonlocal p
        v = struct.unpack_from('<' + fmt, b, p)[0]; p += struct.calcsize('<' + fmt); return v
    def st():
        nonlocal p
        n = rd('H'); s = b[p:p+n].decode('utf8', 'replace'); p += n; return s
    def pay(t):
        nonlocal p
        if t in (1, 2, 3, 4, 5, 6): return (B, S, I, L, F, D)[t-1](rd('bhiqfd'[t-1]))
        if t == 7: n = rd('i'); v = b[p:p+n]; p += n; return v
        if t == 8: return st()
        if t == 9:
            et = rd('B'); n = rd('i'); return [pay(et) for _ in range(n)]
        if t == 10:
            d = {}
            while (tt := rd('B')): k = st(); d[k] = pay(tt)
            return d
        if t == 11: n = rd('i'); return [rd('i') for _ in range(n)]
        raise ValueError(t)
    rd('B'); st(); return pay(10)

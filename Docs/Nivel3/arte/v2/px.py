"""tiny pixel-art helpers for 16px sprites (index grids of hex colors)"""
import numpy as np, math, random
from PIL import Image
P = {'K': '110523', 'd': '1A1028', 's': '2A1E3D', 'm': '3D2F54', 'l': '56486E', 'L': '776A8C', 'g': 'A49BB5', 'W': 'DCD6E8',
     'c': '1C8C9E', 'C': '2FD3D6', 'a': '8DF7E8', 'w': 'E0FFF9', 'z': '0B2A3A',
     'q': '12301F', 'h': '1F5A35', 'e': '3FA34D', 'y': '9BE36B',
     'r': 'F2564B', 'R': '7A1530', 'p': 'F7878A', 'Y': 'FFF1A8', 'o': 'F3C53C',
     'b': '3A2218', 'n': '6B4026', 't': '9C6A3A',
     'v': '4A1F6B', 'V': '8A3FC7', 'u': 'C58AF0', 'U': 'F0D6FF'}

class G:
    def __init__(s, w, h): s.w, s.h = w, h; s.g = np.full((h, w), '', dtype='<U1')
    def copy(s):
        n = G(s.w, s.h); n.g = s.g.copy(); return n
    def px(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h: s.g[y, x] = c
    def get(s, x, y):
        return s.g[y, x] if 0 <= x < s.w and 0 <= y < s.h else ''
    def rows(s, rows, ox=0, oy=0):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c not in '. ': s.px(ox+i, oy+j, c)
    def fill(s, m, c):
        s.g[m] = c
    def mask(s): return s.g != ''
    def outline(s, c='K', diag=False):
        m = s.mask(); r = np.zeros_like(m)
        r[1:] |= m[:-1]; r[:-1] |= m[1:]; r[:, 1:] |= m[:, :-1]; r[:, :-1] |= m[:, 1:]
        if diag:
            r[1:, 1:] |= m[:-1, :-1]; r[:-1, :-1] |= m[1:, 1:]; r[1:, :-1] |= m[:-1, 1:]; r[:-1, 1:] |= m[1:, :-1]
        s.g[r & ~m] = c
    def shift(s, dx, dy):
        n = G(s.w, s.h)
        for y in range(s.h):
            for x in range(s.w):
                if s.g[y, x]: n.px(x+dx, y+dy, s.g[y, x])
        return n
    def over(s, o, dx=0, dy=0):
        for y in range(o.h):
            for x in range(o.w):
                if o.g[y, x]: s.px(x+dx, y+dy, o.g[y, x])
    def recolor(s, mp):
        n = s.copy()
        for a, b in mp.items(): n.g[s.g == a] = b
        return n
    def img(s):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        for k, v in P.items():
            m = s.g == k
            a[m] = [int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255]
        return Image.fromarray(a)

def strip(frames):
    w, h = frames[0].w, frames[0].h
    im = Image.new('RGBA', (w*len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames): im.paste(f.img(), (i*w, 0))
    return im

def preview(path, sheets, scale=6, bg=(60, 50, 80, 255)):
    W = max(s.width for s in sheets) + 4; Hh = sum(s.height + 4 for s in sheets)
    o = Image.new('RGBA', (W, Hh), bg); y = 0
    for s in sheets: o.alpha_composite(s, (0, y)); y += s.height + 4
    o.resize((W*scale, Hh*scale), 0).save(path)

def shards(base, t, seed=0, cols=None, gravity=True):
    """explode the pixels of a grid outward; t 0..1"""
    r = random.Random(seed); n = G(base.w, base.h)
    cx, cy = base.w/2, base.h/2
    ys, xs = np.where(base.mask())
    for x, y in zip(xs, ys):
        if r.random() < t*0.55: continue
        dx, dy = x-cx, y-cy; d = math.hypot(dx, dy) or 1
        sp = r.uniform(0.5, 1.3)
        nx = x + dx/d*t*6*sp; ny = y + dy/d*t*4*sp + (t*t*6 if gravity else 0)
        c = base.g[y, x]
        if cols and c in cols: c = cols[c]
        n.px(nx, ny, c)
    return n

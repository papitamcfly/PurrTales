import numpy as np, math, random
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
W, H = 384, 216
B4 = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16 + 1/32
def bayer(h, w, ox=0, oy=0):
    yy, xx = np.mgrid[0:h, 0:w]
    return B4[(yy+oy) % 4, (xx+ox) % 4]
def rgb(c): return np.array([int(c[i:i+2], 16) for i in (0, 2, 4)] + [255], np.uint8)
class Layer:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h
        s.a = np.zeros((h, w, 4), np.uint8)
        s.B = bayer(h, w)
    def put(s, m, c): s.a[m] = rgb(c)
    def px(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x] = rgb(c)
    def ramp(s, m, t, cols, soft=0.35):
        n = len(cols); v = np.clip(t, 0, 0.9999) * n
        i = np.floor(v).astype(int); fr = v - i
        up = (fr > 1 - soft) & (((fr - (1 - soft)) / soft) > s.B)
        i = np.minimum(i + up, n - 1)
        for k, c in enumerate(cols): s.put(m & (i == k), c)
    def over(s, o, dx=0, dy=0):
        src = o.a if isinstance(o, Layer) else o
        h, w = src.shape[:2]
        x0, y0 = max(0, dx), max(0, dy); x1, y1 = min(s.w, dx + w), min(s.h, dy + h)
        if x1 <= x0 or y1 <= y0: return
        sub = src[y0-dy:y1-dy, x0-dx:x1-dx]; m = sub[:, :, 3] > 0
        s.a[y0:y1, x0:x1][m] = sub[m]
    def img(s): return Image.fromarray(s.a)
    def mask(s): return s.a[:, :, 3] > 0
# ---------- shape masks ----------
def poly(pts, w=W, h=H):
    im = Image.new('1', (w, h), 0); ImageDraw.Draw(im).polygon([tuple(map(float, p)) for p in pts], fill=1); return np.array(im)
def ellipse(cx, cy, rx, ry, w=W, h=H):
    im = Image.new('1', (w, h), 0); ImageDraw.Draw(im).ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=1); return np.array(im)
def caps(pts, r, w=W, h=H):
    im = Image.new('1', (w, h), 0); d = ImageDraw.Draw(im)
    tot = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(pts, pts[1:])) or 1; acc = 0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0]-a[0], b[1]-a[1]); n = int(L*2) + 1
        for i in range(n+1):
            t = i/n; x = a[0]+(b[0]-a[0])*t; y = a[1]+(b[1]-a[1])*t
            rr = r((acc + L*t)/tot) if callable(r) else r
            d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=1)
        acc += L
    return np.array(im)
def line_pts(pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = int(max(abs(b[0]-a[0]), abs(b[1]-a[1]))) + 1
        for i in range(n): out.append((a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n))
    out.append(pts[-1]); return out
def bez(p0, p1, p2, n=20):
    return [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in np.linspace(0, 1, n)]
# ---------- volumetric shading ----------
def shade(L, m, cols, light=(-0.55, -0.83), depth=6.0, amb=0.0, rim=None, rimdir=None, soft=0.35, noise=None, gain=1.0):
    """Puffy volumetric shading of mask m with ramp cols (dark->light)."""
    if not m.any(): return
    d = ndi.distance_transform_edt(m)
    hgt = np.sqrt(np.minimum(d, depth) / depth)
    hgt = ndi.gaussian_filter(hgt, 0.8)
    gy, gx = np.gradient(hgt)
    nz = 0.35
    nx, ny = -gx, -gy
    ln = math.hypot(*light)
    lx, ly = light[0]/ln, light[1]/ln
    lam = (nx*lx + ny*ly) * 3.2 * gain + 0.5 + amb + 0.25*(hgt-0.5)
    if noise is not None: lam = lam + noise
    L.ramp(m, lam, cols, soft)
    if rim:
        rx, ry = rimdir or (-lx, -ly)
        edge = m & (d <= 1.01)
        facing = (nx*rx + ny*ry) > 0.05
        L.put(edge & facing, rim)
def outline(L, m, col='110523', inner=None):
    ring = ndi.binary_dilation(m, structure=[[0,1,0],[1,1,1],[0,1,0]]) & ~m
    L.put(ring, col)
    return ring
def selout(L, m, dark):
    """darken outermost pixels of m (selective outline)."""
    e = m & ~ndi.binary_erosion(m, structure=[[0,1,0],[1,1,1],[0,1,0]])
    L.put(e, dark)
# ---------- light / glow ----------
GLOWS = {
 'gold':  ['5A2A1A','9C4A22','D9772B','F3A63C','F3C53C','FFF1A8'],
 'cyan':  ['0B2A3A','10506A','1C8C9E','2FD3D6','8DF7E8','E0FFF9'],
 'purple':['2B0F45','4A1A6E','6D3290','9B4FC9','D08CF2','DCD6E8'],
 'red':   ['3B0D1E','7A1530','C4283C','F2564B','F7878A','FFF1A8'],
 'white': ['3D2F54','56486E','776A8C','A49BB5','DCD6E8','E0FFF9'],
}
def glow_disc(L, cx, cy, r, kind, core=0.35, strength=1.0, under=None):
    yy, xx = np.mgrid[0:L.h, 0:L.w]
    d = np.hypot(xx-cx, yy-cy)/max(r, 0.5)
    t = np.clip((1-d), 0, 1)**1.6 * strength
    m = t > 0.06
    if under is not None: m &= under
    cols = GLOWS[kind]
    L.ramp(m, np.clip(t*1.15, 0, 1), cols, 0.5)
def glow_line(L, pts, r, kind, strength=1.0, jitter=0.0, seed=0):
    m = np.zeros((L.h, L.w), bool); yy, xx = np.mgrid[0:L.h, 0:L.w]
    t = np.zeros((L.h, L.w))
    rnd = random.Random(seed)
    for (x, y) in line_pts(pts):
        x += rnd.uniform(-jitter, jitter); y += rnd.uniform(-jitter, jitter)
        x0, x1 = int(max(0, x-r-1)), int(min(L.w, x+r+2)); y0, y1 = int(max(0, y-r-1)), int(min(L.h, y+r+2))
        if x1 <= x0 or y1 <= y0: continue
        sub = np.clip(1 - np.hypot(xx[y0:y1, x0:x1]-x, yy[y0:y1, x0:x1]-y)/r, 0, 1)
        t[y0:y1, x0:x1] = np.maximum(t[y0:y1, x0:x1], sub)
    t = t**1.3 * strength
    L.ramp(t > 0.06, np.clip(t*1.1, 0, 1), GLOWS[kind], 0.5)
def light_tint(L, m, amt_map, kind):
    """recolor existing pixels toward a light color family (cheap colored light)."""
    pass
def noise2(w, h, s, seed, oct=3):
    rnd = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct):
        sc = max(1, s/2**o); gh, gw = int(h/sc)+3, int(w/sc)+3
        g = rnd.random((gh, gw))
        z = ndi.zoom(g, (sc, sc), order=3)[:h, :w]
        out += z*amp; tot += amp; amp *= 0.5
    return out/tot
def stars(L, n, seed, ymax, cols=('DCD6E8','A3B4D6','6478A8'), f=0, NF=1, avoid=None):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.randrange(L.w); y = int(rnd.random()**1.3*ymax); ph = rnd.random()
        tw = (ph + f/NF) % 1
        c = cols[0] if tw < 0.55 else cols[1] if tw < 0.85 else cols[2]
        if avoid is not None and avoid[min(y, L.h-1), x]: continue
        L.px(x, y, c)
        if rnd.random() < 0.06 and tw < 0.4:
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)): L.px(x+dx, y+dy, cols[2])
def compose(layers):
    out = Layer()
    for l in layers: out.over(l)
    return out
# ---------- additive colored light (re-quantized to master palette) ----------
_PAL = "110523 1A1028 2A1E3D 3D2F54 56486E 776A8C A49BB5 DCD6E8 201331 2F253A 3C3442 5A2A1A 9C4A22 D9772B F3A63C F3C53C FFF1A8 3B0D1E 7A1530 C4283C F2564B F7878A 2B0F45 4A1A6E 6D3290 9B4FC9 D08CF2 0B2A3A 10506A 1C8C9E 2FD3D6 8DF7E8 E0FFF9 12301F 1F5A35 3FA34D 9BE36B 141B3A 23305C 3A4F82 6478A8 A3B4D6 6B3B3A C27B6A F2C1A0 3A2218 6B4026 9C6A3A".split()
PALA = np.array([[int(c[i:i+2], 16) for i in (0, 2, 4)] for c in _PAL], float)
TINT = {'gold': (255, 170, 60), 'cyan': (60, 230, 235), 'purple': (190, 90, 255), 'red': (255, 60, 70),
        'white': (220, 225, 255), 'green': (140, 255, 120), 'warm': (255, 200, 140)}
def quant(rgbf, B):
    """nearest palette with ordered-dither between 2 nearest."""
    d = ((rgbf[..., None, :] - PALA[None, None, :, :])**2).sum(-1)
    i1 = d.argmin(-1)
    d1 = np.take_along_axis(d, i1[..., None], -1)[..., 0]
    d2m = d.copy(); np.put_along_axis(d2m, i1[..., None], 1e12, -1)
    i2 = d2m.argmin(-1); d2 = np.take_along_axis(d2m, i2[..., None], -1)[..., 0]
    r1, r2 = np.sqrt(d1), np.sqrt(d2)
    w = r1/np.maximum(r1+r2, 1e-6)   # 0 -> exactly p1
    pick = np.where((w > 0.3) & (w*0.9 > B), i2, i1)
    return PALA[pick].astype(np.uint8)
def light_add(L, sources, region=None):
    """sources: list of (cx, cy, r, kind, strength). Lights existing opaque pixels additively."""
    a = L.a; op = a[:, :, 3] > 0
    if region is not None: op &= region
    acc = np.zeros((L.h, L.w, 3))
    yy, xx = np.mgrid[0:L.h, 0:L.w]
    for (cx, cy, r, kind, st) in sources:
        t = np.clip(1 - np.hypot(xx-cx, yy-cy)/r, 0, 1)**1.8*st
        acc += t[..., None]*np.array(TINT[kind])
    m = op & (acc.sum(-1) > 6)
    if not m.any(): return
    base = a[:, :, :3].astype(float)
    new = np.clip(base*(1 + acc/255.0*0.9) + acc*0.55, 0, 255)
    q = quant(new[m], L.B[m])
    a[:, :, :3][m] = q
def bloom(L, cx, cy, r, kind, strength=1.0):
    """light + bright core drawn onto everything (incl. transparent) - for magic orbs in the air"""
    light_add(L, [(cx, cy, r, kind, strength)])
def finish(layers, lights):
    """compose layers, apply lights; return (composite Layer, light-diff Layer)"""
    c = compose(layers)
    before = c.a.copy()
    if lights: light_add(c, lights)
    diff = Layer(); ch = (c.a != before).any(-1); diff.a[ch] = c.a[ch]
    return c, diff

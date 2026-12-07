import sys, math, random
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import Layer, poly, ellipse, caps, shade, outline, rgb, bez, line_pts
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
S = 48
BOSS = ['110523','1A1028','2B0F45','4A1A6E','6D3290']
BONE = ['3D2F54','776A8C','A49BB5','DCD6E8']
def part(L, m, cols, light=(-0.4,-0.9), depth=4, rim=None):
    outline(L, m, '110523'); shade(L, m, cols, light=light, depth=depth, soft=0.15)
    if rim:
        e = m & ~np.roll(m, 1, 0); L.put(e, rim)
def wraith(f=0, mode='float', t=0.0):
    L = Layer(S, S)
    bob = [0, -1, -1, 0][f % 4] if mode in ('float','cast') else 0
    W = lambda x, y: (x, y + bob)
    # cloak wings (tattered), spread wider when casting
    spread = 3 if mode == 'cast' else 0
    droop = 3 if mode == 'stun' else 0
    hem = []
    for i in range(9):
        x = 41 + spread - i * (34 + 2*spread) / 8
        hem.append(W(x, 44 - (0 if i % 2 == 0 else 5) + (1 if (i + f) % 3 == 0 else 0)))
    cloak = [W(17, 16 + droop), W(31, 16 + droop), W(38 + spread, 22), W(44 + spread, 30 - spread*2), W(42 + spread, 38)] + hem + \
            [W(6 - spread, 38), W(4 - spread, 30 - spread*2), W(10 - spread, 22)]
    m = poly(cloak, S, S)
    part(L, m, BOSS, depth=7, rim='6D3290')
    # fold lines + red runes
    for k in range(-2, 3):
        for x, y in bez(W(24 + k*3, 20), W(24 + k*5, 30), W(24 + k*7, 41), 20)[1:]:
            if m[int(min(S-1, y)), int(min(S-1, max(0, x)))]: L.px(x, y, '110523')
    for k, y in enumerate(range(24, 40, 4)):
        L.px(24, y + bob, 'F2564B' if (k + f) % 2 else 'C4283C')
    L.px(20, 30 + bob, 'C4283C'); L.px(28, 30 + bob, 'C4283C')
    # shoulders with spikes
    for sg in (-1, 1):
        pm = poly([W(24 + sg*5, 17 + droop), W(24 + sg*12, 18 + droop), W(24 + sg*13, 23 + droop), W(24 + sg*5, 22 + droop)], S, S)
        part(L, pm, ['2A1E3D','3D2F54','56486E','776A8C'], depth=2, rim='A49BB5')
        sp = poly([W(24 + sg*9, 18 + droop), W(24 + sg*14, 11 + droop), W(24 + sg*12, 19 + droop)], S, S)
        part(L, sp, ['3D2F54','776A8C','A49BB5'], depth=1)
    # head: horned skull-crown with red eyes (hood thrown back)
    hy = 9 + droop
    hood = poly([W(16, 18 + droop), W(17, hy + 2), W(24, hy - 3), W(31, hy + 2), W(32, 18 + droop)], S, S)
    part(L, hood, BOSS, depth=3)
    skull = ellipse(24, hy + 5 + bob, 5.2, 5.6, S, S)
    part(L, skull, BONE, depth=3)
    jaw = poly([W(20, hy + 8), W(28, hy + 8), W(27, hy + 12), W(21, hy + 12)], S, S)
    part(L, jaw, BONE, depth=1)
    for x in (22, 24, 26): L.px(x, hy + 10 + bob, '110523')
    # horns
    for sg in (-1, 1):
        hpts = [W(24 + sg*3, hy + 1), W(24 + sg*8, hy - 2), W(24 + sg*10, hy - 8)]
        hm = caps(hpts, lambda t: 1.6*(1 - 0.7*t), S, S)
        part(L, hm, ['3D2F54','776A8C','A49BB5','DCD6E8'], depth=1)
    # crown of red spikes above the skull
    for dx, h in ((-3, 2), (0, 3), (3, 2)):
        for k in range(h): L.px(24 + dx, hy - 2 - k + bob, 'F2564B' if k == h-1 else 'C4283C')
        L.px(24 + dx, hy - 1 + bob, '7A1530')
    # eye sockets
    eyecol = 'FFF1A8' if mode == 'hurt' else ('776A8C' if mode == 'stun' else 'F2564B')
    for ex in (21, 26):
        for dx in (0, 1):
            for dy in (0, 1): L.px(ex + dx, hy + 4 + dy + bob, '110523')
        L.px(ex + (1 if ex == 21 else 0), hy + 4 + bob, eyecol)
    # nose
    L.px(24, hy + 7 + bob, '110523'); L.px(23, hy + 7 + bob, '3D2F54')
    # claws / arms
    for sg in (-1, 1):
        if mode == 'cast':
            a = caps([W(24 + sg*10, 22), W(24 + sg*14, 16), W(24 + sg*15, 11)], 2.2, S, S)
            hand = (24 + sg*15, 10 + bob)
        else:
            a = caps([W(24 + sg*10, 22), W(24 + sg*14, 28), W(24 + sg*15, 33 + droop)], 2.2, S, S)
            hand = (24 + sg*15, 34 + bob + droop)
        part(L, a, BOSS, depth=2, rim='6D3290')
        for k in range(3):
            ang = (-math.pi/2 if mode == 'cast' else math.pi/2) + (k - 1)*0.45
            for d in range(1, 4): L.px(hand[0] + math.cos(ang)*d, hand[1] + math.sin(ang)*d, 'A49BB5' if d < 3 else 'DCD6E8')
    # orbiting crystal shards
    if mode in ('float', 'cast'):
        for k in range(3):
            ang = f*0.5 + k*2*math.pi/3
            cx, cy = 24 + math.cos(ang)*21, 26 + math.sin(ang)*6 + bob
            if math.sin(ang) < -0.2 and mode == 'float': continue
            for (dx, dy, c) in ((0,-1,'D08CF2'),(0,0,'9B4FC9'),(0,1,'4A1A6E'),(-1,0,'6D3290'),(1,0,'D08CF2')): L.px(cx+dx, cy+dy, c)
    if mode == 'cast':
        # energy between the raised claws
        r = random.Random(f)
        for k in range(18):
            x = r.uniform(10, 38); y = r.uniform(4, 12) + bob
            L.px(x, y, r.choice(('D08CF2','F2564B','9B4FC9','FFF1A8')))
        for x in range(10, 39):
            y = 8 + bob + round(2*math.sin(x*0.6 + f))
            L.px(x, y, 'D08CF2' if x % 2 else 'F2564B')
    if mode == 'stun':
        for k in range(3):
            ang = f*1.2 + k*2.1
            L.px(24 + math.cos(ang)*7, hy - 3 + math.sin(ang)*2, 'F3C53C')
            L.px(24 + math.cos(ang)*7 + 1, hy - 3 + math.sin(ang)*2, 'FFF1A8')
    return L
def hurt(L):
    a = L.a; m = a[:, :, 3] > 0
    lum = a[:, :, :3].mean(-1)
    out = Layer(S, S)
    out.ramp(m, lum/255*0.8 + 0.3, ['776A8C','A49BB5','DCD6E8','E0FFF9'], 0.3)
    return out
def dissolve(L, t, seed):
    out = Layer(S, S); r = random.Random(seed)
    ys, xs = np.where(L.a[:, :, 3] > 0)
    for x, y in zip(xs, ys):
        if r.random() < t*0.9: 
            if r.random() < 0.15:
                nx = x + (x-24)/12*t*8 + r.uniform(-1,1); ny = y - t*10*r.random()
                out.px(nx, ny, r.choice(('D08CF2','9B4FC9','F2564B')))
            continue
        out.a[y, x] = L.a[y, x]
    return out
def frames():
    fr = [wraith(k, 'float') for k in range(4)]
    fr += [wraith(k, 'cast') for k in range(4)]
    fr += [hurt(wraith(0, 'hurt')), wraith(1, 'hurt')]
    fr += [wraith(k, 'stun') for k in range(4)]
    base = wraith(0, 'stun')
    fr += [dissolve(base, t, 50+i) for i, t in enumerate((0.1, 0.25, 0.45, 0.65, 0.85, 1.0))]
    return fr
if __name__ == '__main__':
    fs = frames()
    im = Image.new('RGBA', (S*len(fs), S))
    for i, L in enumerate(fs): im.paste(L.img(), (i*S, 0))
    im.save((sys.argv[1] if len(sys.argv) > 1 else 'Villano_Forma_Verdadera.png'))
    print(len(fs))

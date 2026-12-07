import sys, math, random; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
from px import G, strip
px.P.update({'H':'201331','h':'2F253A','j':'3C3442','f':'F2C1A0','F':'C27B6A','e':'6B3B3A','O':'D9772B','T':'2F253A','u':'201331',
             'C':'6D3290','x':'4A1A6E','X':'2B0F45','Q':'9B4FC9','G':'F3C53C','B':'9C4A22','N':'5A2A1A','w':'3A2218','n':'6B4026','D':'D08CF2','I':'F7878A'})
def rows(g, rr, ox, oy):
    for j,r in enumerate(rr):
        for i,c in enumerate(r):
            if c != '.': g.px(ox+i, oy+j, c)
HEAD = [
 "..K........K..",
 ".KhK......KhK.",
 ".KIhKKKKKKhIK.",
 "KHhHHHjHHHHhHK",
 "KHHHjHHHHjHHHK",
 "KHHHHHHHHHHHHK",
 "KHHhHHhHHhHHHK",
 "KHhfHffffHfhHK",
 "KHffffffffffHK",
 "KHfKKffffKKfHK",
 "KhfGKffffGKfhK",
 "KhfGGffffGGfhK",
 ".KfOOfFFfOOfK.",
 ".KIffffeffffIK."[:14],
 "..KFffffffFK..",
 "...KKKKKKKK...",
]
HEAD_BLINK = list(HEAD)
HEAD_BLINK[10] = "KhffffffffffhK"
HEAD_BLINK[11] = "KhfKKffffKKfhK"
def body(g, bob=0, legs=(0,0), cape=0, arm=0, staff='hold', glow=0, f=0):
    oy = bob
    # cape (behind)
    cw = [ (8,24),(8,24),(7,25),(7,25),(7,25),(6,26),(6,26),(6,26),(6,26),(6,26),(7,25),(7,25) ]
    for i,(a,b) in enumerate(cw):
        y = 16+i+oy
        sway = (1 if (i>6 and cape) else 0)
        for x in range(a-sway, b-sway+1):
            c = 'x' if x < 10 or x > 22 else 'X'
            if x in (a-sway, b-sway) or y == 27+oy: c = 'K'
            g.px(x, y, c)
    # legs / boots
    for k,(lx) in enumerate((12,17)):
        dy = legs[k]
        for y in range(25+oy, 28+dy):
            for x in range(lx, lx+3): g.px(x, y, 'u' if x<lx+2 else 'T')
        for x in range(lx-1, lx+4):
            g.px(x, 28+dy, 'n'); g.px(x, 29+dy, 'K')
        g.px(lx-1, 28+dy, 'K'); g.px(lx+3, 28+dy, 'K'); g.px(lx, 28+dy, 'B')
    # tunic
    for i in range(10):
        y = 16+i+oy; hw = 4+ (i+1)//3
        for x in range(16-hw, 16+hw):
            c = 'j' if x < 15-hw//2 else 'T' if x < 16+hw-2 else 'u'
            if x in (16-hw, 16+hw-1): c = 'K'
            g.px(x, y, c)
    for x in range(11, 21): g.px(x, 26+oy, 'K')
    for x in range(12, 20): g.px(x, 22+oy, 'N')
    g.px(15, 22+oy, 'G'); g.px(16, 22+oy, 'G')
    for y in range(23+oy, 26+oy): g.px(16, y, 'u')
    # collar (cape front)
    for x in range(10, 22): g.px(x, 16+oy, 'C'); g.px(x, 15+oy, 'K')
    g.px(10,16+oy,'K'); g.px(21,16+oy,'K')
    for x in range(11,21): g.px(x,17+oy,'x' if x in (11,20) else 'C')
    # medallion
    for (dx,dy,c) in ((15,18,'K'),(16,18,'K'),(14,19,'K'),(15,19,'G'),(16,19,'G'),(17,19,'K'),(15,20,'K'),(16,20,'K')):
        g.px(dx, dy+oy, c)
    g.px(15,19+oy,'O'); 
    # left arm (down)
    for y in range(18+oy, 23+oy): g.px(10, y, 'j'); g.px(9, y, 'K')
    g.px(10, 23+oy, 'f'); g.px(9,23+oy,'K'); g.px(10,24+oy,'K'); g.px(11,23+oy,'K')
    # right arm + staff
    if staff == 'hold':
        sx = 23; top = 6+oy
        for y in range(top+3, 30): g.px(sx, y, 'n' if y%3 else 'w')
        for y in range(18+oy, 22+oy): g.px(21, y, 'T'); g.px(22, y, 'K')
        g.px(22, 21+oy, 'f'); g.px(23, 21+oy, 'f'); g.px(24, 21+oy, 'K'); g.px(22,22+oy,'K'); g.px(23,22+oy,'K')
        orb = (sx, top+1)
    else:  # cast: staff raised forward-up
        sx = 25; top = 2+oy
        for y in range(top+3, 22+oy): g.px(sx, y, 'n' if y%3 else 'w')
        for y in range(15+oy, 19+oy): g.px(21+ (y-15-oy)//2, y, 'T')
        g.px(23, 15+oy, 'f'); g.px(23,16+oy,'f'); g.px(22,15+oy,'K')
        orb = (sx, top+1)
    # crescent + orb
    ox, oy2 = orb
    for (dx,dy) in ((-2,0),(-2,1),(-1,2),(2,0),(2,1),(1,2)): g.px(ox+dx, oy2+dy, 'O')
    for (dx,dy) in ((-3,0),(-3,1),(-2,2),(3,0),(3,1),(2,2),(-1,3),(0,3),(1,3)): g.px(ox+dx, oy2+dy, 'K')
    for (dx,dy) in ((-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)): g.px(ox+dx, oy2+dy, 'G')
    for (dx,dy) in ((-1,-2),(0,-2),(1,-2),(-2,-1),(2,-1)): g.px(ox+dx, oy2+dy, 'K')
    g.px(ox-1, oy2-1, 'L'); g.px(ox, oy2+1, 'O'); g.px(ox+1, oy2+1, 'O')
    if glow: g.px(ox, oy2, 'L')
    if glow:
        r = random.Random(f)
        for k in range(10):
            a = r.random()*6.28; d = r.uniform(2.5, 5.5)
            g.px(ox+math.cos(a)*d, oy2+math.sin(a)*d, r.choice('GLO'))
    return g
def frame(bob=0, legs=(0,0), cape=0, staff='hold', glow=0, blink=False, f=0, headdy=0):
    g = G(32,32)
    body(g, bob, legs, cape, staff=staff, glow=glow, f=f)
    rows(g, HEAD_BLINK if blink else HEAD, 9, 1+bob+headdy)
    # hair strands over forehead
    return g
def frames():
    fr = []
    fr += [frame(0), frame(0), frame(1), frame(1, blink=True)]                       # idle
    fr += [frame(0,(0,-1),1), frame(1,(0,0)), frame(0,(-1,0),1), frame(1,(0,0))]       # walk
    fr += [frame(-1,(-1,-2),0)]                                                     # jump
    fr += [frame(0,(0,0),1)]                                                        # fall
    fr += [frame(0, staff='cast', glow=1, f=k) for k in range(4)]                   # cast
    return fr
if __name__ == '__main__':
    fs = frames(); im = strip(fs)
    im.save((sys.argv[1] if len(sys.argv) > 1 else 'Hechicero.png'))
    from PIL import Image
    print(len(fs))

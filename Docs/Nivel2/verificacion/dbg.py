# -*- coding: utf-8 -*-
import sys, importlib
import tas as T
import plano2
from plano2 import ROOMS
plano2.load_all()
rid = sys.argv[1]
every = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
r = [x for x in ROOMS if x.id == rid][0]
s = r.make_sim()
err = ""
try:
    T.run(s, r.solution, 60)
except Exception as e:
    err = str(e)
g = [list(row) for row in r.ascii()]
pts = [p for p in s.trace if isinstance(p, tuple) and len(p) == 2 and isinstance(p[0], float)]
for i, (x, y) in enumerate(pts):
    c, rr = int(x), r.h - 1 - int(y)
    if 0 <= c < r.w and 0 <= rr < r.h and g[rr][c] == ".":
        g[rr][c] = "*"
print("    " + "".join(str(i // 10) for i in range(r.w)))
print("    " + "".join(str(i % 10) for i in range(r.w)))
for i, row in enumerate(g):
    print("%2d  %s" % (i, "".join(row)))
k = 0
for i, (x, y) in enumerate(pts):
    t = i * 0.02
    if abs(t / every - round(t / every)) < 1e-6:
        print("t=%.2f x=%.2f y=%.2f(fila pies %.2f)" % (t, x, y, r.h - (y - 0.425)))
print("events", s.events[:40])
print("trace", [e for e in s.trace if not (isinstance(e, tuple) and len(e) == 2 and isinstance(e[0], float))][:20])
print("dead", s.dead, s.death_reason, "exited", s.exited, err)

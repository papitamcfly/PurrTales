# -*- coding: utf-8 -*-
"""Pruebas unitarias de los 12 elementos nuevos del simulador (sim3.py): cada pieza hace lo que dice su ficha."""
import math
import tas as T
from plano2 import Room, settle, run_to, gnd, rising_done, steer, feet

results = []


def check(name, cond, info=""):
    results.append((name, bool(cond), info))


def mk(w, h, rows_fn, ents=()):
    r = Room("T", "prueba", "A", "prueba", w, h)
    rows_fn(r)
    for k, kw in ents:
        r.add(k, **kw)
    return r


def run(r, script, spawn=None, max_t=8):
    if spawn:
        r.spawn_override = spawn
    r.entry = r.entry or ("L", r.h - 3)
    r.exit = r.exit or ("R", r.h - 3)
    s = r.make_sim()
    try:
        T.run(s, script, max_t)
    except Exception as e:
        s.err = str(e)
    return s


def hyper(s):
    yield from T.dash(s, 1, 0, 1)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, 1, 0.6)


# 1 runa de impulso
r = mk(30, 8, lambda r: r.rect(0, 5, 29, 7, "#").rect(4, 5, 5, 5, ")"))
peak = []
def sc(s):
    yield from T.until(s, lambda q: q.x > 6.0, 1, 0, 3)
    peak.append(s.vx)
s = run(r, sc, (1.0, 3.43))
check("runa: sube a 16 u/s", peak and peak[0] > 15.0, "vx=%.1f" % (peak[0] if peak else 0))

# 2 senda de prisa: a 9 u/s se cae, con runa (16 u/s) se cruza sosteniendo la dirección
def senda(r):
    r.rect(0, 5, 6, 7, "#").rect(3, 5, 4, 5, ")").rect(7, 5, 14, 5, "k").rect(15, 5, 29, 7, "#")
r = mk(30, 8, senda)
s = run(r, lambda s: run_to(s, 20, 1), (1.0, 3.43))
check("senda: con prisa se cruza", s.x >= 19.9 and not s.dead, "x=%.1f" % s.x)
r = mk(30, 8, lambda r: r.rect(0, 5, 6, 7, "#").rect(7, 5, 14, 5, "k").rect(15, 5, 29, 7, "#"))
s = run(r, lambda s: run_to(s, 20, 1, 3), (1.0, 3.43))
check("senda: corriendo normal se cae", s.dead or s.y < 2.0, "y=%.1f" % s.y)

# 3 velo de prisa: el dash (22) choca, el hyperdash (25) lo cruza
def velo(r):
    r.rect(0, 5, 29, 7, "#").rect(12, 0, 12, 4, "V")
r = mk(30, 8, velo)
def sc(s):
    yield from settle(s, 9.0)
    yield from T.dash(s, 1, 0, 1)
    yield from T.wait(s, 0.6)
s = run(r, sc, (2.0, 3.43))
check("velo: el dash normal choca", s.x < 12.0, "x=%.1f" % s.x)
def sc(s):
    yield from settle(s, 8.0)
    yield from hyper(s)
    yield from T.wait(s, 0.6)
s = run(r, sc, (2.0, 3.43))
check("velo: el hyperdash lo cruza", s.x > 13.0, "x=%.1f" % s.x)

# 4 escarcha: el hyperdash se conserva
r = mk(60, 8, lambda r: r.rect(0, 5, 59, 7, "i"))
v = []
def sc(s):
    yield from settle(s, 3.0, 4)
    yield from T.dash(s, 1, 0, 1)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, 1, 0.0)
    yield from T.until(s, gnd, 1, 0, 2)
    yield from T.wait(s, 0.5)
    v.append(s.vx)
s = run(r, sc, (1.0, 3.43))
check("escarcha: conserva el hyperdash", v and v[0] > 20.0, "vx tras 0.5 s=%.1f" % (v[0] if v else 0))

# 5 burbuja: atrapa, apunta y lanza a 24 u/s
r = mk(30, 20, lambda r: r.rect(0, 17, 29, 19, "#"), [("bubble", dict(c=8, r=16))])
v = []
def sc(s):
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 3)
    s.inp.mx, s.inp.my = 1, 1
    yield from T.until(s, lambda q: q.captured is None, 1, 1, 1)
    yield
    v.append((s.vx, s.vy))
    yield from T.wait(s, 0.5)
s = run(r, sc, (2.0, 4.0))
check("burbuja: sale ↗ a 24 u/s", v and abs(math.hypot(*v[0]) - 24) < 0.6 and v[0][1] > 10, "v=%s" % (v[:1],))

# 6 cañón: dispara en el medio golpe a 26 u/s
r = mk(40, 10, lambda r: r.rect(0, 7, 39, 9, "#"), [("cannon", dict(c=6, r=6, dir=(1, 0)))])
v = []
def sc(s):
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 3)
    yield from T.until(s, lambda q: q.captured is None, 0, 0, 1)
    yield
    v.append((round(s.t, 2), s.vx))
s = run(r, sc, (2.0, 3.43))
check("cañón: 26 u/s en el medio golpe", v and abs(v[0][1] - 26) < 0.5 and abs(((v[0][0] - 0.02) % 0.6)) < 0.03, "t,vx=%s" % (v[:1],))

# 7 bloque de eco: cada dash lo mueve 3 tiles
r = mk(30, 10, lambda r: r.rect(0, 7, 29, 9, "#"), [("echo", dict(a=(12, 3), b=(24, 3), w=2, h=2))])
xs = []
def sc(s):
    yield from settle(s, 3.0)
    x0 = s.movers[0].x
    yield from T.dash(s, 1, 0, 0)
    yield from T.wait(s, 0.6)
    xs.append(s.movers[0].x - x0)
s = run(r, sc, (2.0, 3.43))
check("eco: el dash lo desliza 3 tiles", xs and abs(xs[0] - 3.0) < 0.01, "dx=%s" % xs)

# 8 espejo arcano: el rayo rebota y abre portal en la superficie clara
def esp(r):
    r.rect(0, 9, 29, 11, "#").put(20, 6, "/").rect(18, 0, 22, 1, "#").rect(19, 1, 21, 1, "P")
r = mk(30, 12, esp)
ok = []
def sc(s):
    yield from settle(s, 4.0)
    yield from T.fire(s, "blue", 20.5, 5.5)
    ok.append("blue" in s.portals and s.portals["blue"][3] == -1)
s = run(r, sc, (2.0, 2.43 + 0.0))
check("espejo: portal a la vuelta de la esquina", ok and ok[0], "portales=%s" % s.portals)

# 9 gong: el dash no basta, el hyperdash sí abre las rejas
def gongr(r):
    r.rect(0, 7, 39, 9, "#").rect(30, 0, 30, 6, "Q")
r = mk(40, 10, gongr, [("gong", dict(c=14, r=6))])
def sc(s):
    yield from settle(s, 10.0)
    yield from T.dash(s, 1, 0, 1)
    yield from run_to(s, 36, 1, 3)
s = run(r, sc, (2.0, 3.43))
check("gong: con dash normal no abre", s.x < 30.0 and any(e[0] == "gong-lento" for e in s.events), "x=%.1f" % s.x)
def sc(s):
    yield from settle(s, 9.0)
    yield from hyper(s)
    yield from run_to(s, 36, 1, 3)
s = run(r, sc, (2.0, 3.43))
check("gong: con hyperdash abre las rejas", s.x >= 35.9 and any(e[0] == "gong" for e in s.events), "x=%.1f" % s.x)

# 10 llave y cerradura
r = mk(30, 10, lambda r: r.rect(0, 7, 29, 9, "#").rect(20, 0, 20, 6, "K"), [("key", dict(c=8, r=6))])
s = run(r, lambda s: run_to(s, 25, 1, 4), (2.0, 3.43))
check("llave: abre la cerradura", s.x >= 24.9 and s.lock_open, "x=%.1f" % s.x)

# 11 levedad: el salto sube mucho más
def jump_h(lowgrav):
    r = mk(20, 30, lambda r: r.rect(0, 27, 19, 29, "#"), [("lowgrav", dict(rect=(0, 0, 19, 26)))] if lowgrav else [])
    top = []
    def sc(s):
        yield from settle(s, 5.0)
        yield from T.jump(s, 0, 2.0)
        yield from T.until(s, lambda q: q.vy <= 0, 0, 0, 4)
        top.append(feet(s) - 3.0)
    run(r, sc, (5.0, 3.43))
    return top[0] if top else 0
h0, h1 = jump_h(False), jump_h(True)
check("levedad: salto ×%.1f" % (h1 / max(h0, 0.01)), h1 > 2.5 * h0, "normal %.1f, levedad %.1f tiles" % (h0, h1))

# 12 campanillas fugaces
r = mk(40, 10, lambda r: r.rect(0, 7, 39, 9, "#"), [("rush", dict(pts=[(8, 6), (16, 6), (24, 6)], limit=2.0))])
s = run(r, lambda s: run_to(s, 30, 1, 5), (2.0, 3.43))
check("campanillas: corriendo a tiempo", any(e[0] == "campanillas" for e in s.events), str([e for e in s.events if "camp" in e[0]]))
r = mk(40, 10, lambda r: r.rect(0, 7, 39, 9, "#"), [("rush", dict(pts=[(8, 6), (16, 6), (24, 6)], limit=1.0))])
s = run(r, lambda s: run_to(s, 30, 1, 5), (2.0, 3.43))
check("campanillas: tarde se reinician", not any(e[0] == "campanillas" for e in s.events), "")

if __name__ == "__main__":
    bad = 0
    for name, ok, info in results:
        bad += not ok
        print("%s %-40s %s" % ("OK " if ok else "FALLA", name, info))
    print("PIEZAS OK" if bad == 0 else "HAY %d FALLAS" % bad)

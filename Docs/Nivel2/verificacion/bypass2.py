# -*- coding: utf-8 -*-
"""Pruebas de atajos: cada sala debe FALLAR si se le quita la mecánica que enseña, y algunos atajos concretos no llegan."""
import tas as T
import sim2 as S2
import plano2
from plano2 import ROOMS, feet, gnd, settle, steer, hop, run_to, rising_done, touching
plano2.load_all()
R = {r.id: r for r in ROOMS}


def run(room, script=None, patch=None, max_t=40):
    s = room.make_sim()
    if patch:
        patch(s)
    try:
        T.run(s, script or room.solution, max_t)
    except Exception:
        pass
    return s.exited and not s.dead


def no_portals(s):
    s.fire = lambda color, target: False


def no_orbs(s):
    s.orbs = []


def no_wind(s):
    s.winds = []


def no_dash(s):
    s.start_dash = lambda: None


def no_lift(s):
    s.lift = (0.0, 0.0)
    s.lift_t = -99
    orig = s.player_move
    def pm(t, inp):
        s.lift_t = -99
        orig(t, inp)
    s.player_move = pm


def no_bounce(s):
    orig = s.wall_tech
    def wt(side, from_air):
        if s.dash_dir[1] > 0.1:
            # sin wall bounce: el dash ↑ sigue como dash normal
            return
        orig(side, from_air)
    s.wall_tech = wt


def no_moving_portal_boost(s):
    orig = s.check_portals
    def cp():
        before = s.teleports
        S2.S.Sim.check_portals(s)
    s.check_portals = cp


checks = []
# ---- la mecánica de la sala es necesaria
for rid in ["01", "24"]:
    checks.append((rid, "sin dash", run(R[rid], patch=no_dash)))
checks.append(("05", "sin viento", run(R["05"], patch=no_wind)))
for rid in ["07", "14", "19", "23", "26", "27", "28", "30", "31", "37", "38", "40"]:
    checks.append((rid, "sin portales", run(R[rid], patch=no_portals)))
for rid in ["08", "10", "41"]:
    checks.append((rid, "sin orbes", run(R[rid], patch=no_orbs)))
checks.append(("11", "sin impulso del engrane", run(R["11"], patch=no_lift)))
checks.append(("27", "sin impulso del elevador", run(R["27"], patch=no_moving_portal_boost)))
for rid in ["32", "33", "35", "37"]:
    checks.append((rid, "sin wall bounce", run(R[rid], patch=no_bounce)))


# ---- atajos concretos
def jd_up(x, mx_after=1):
    def sc(s):
        yield from settle(s, x, 4)
        yield from T.jump(s, 0, 0.6)
        yield from T.until(s, rising_done, 0)
        yield from T.dash(s, 0, 1)
        yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)
        yield from T.until(s, gnd, mx_after, 0, 3)
        yield from run_to(s, 60, 1)
    return sc


def jd_diag(x):
    def sc(s):
        yield from settle(s, x, 4)
        yield from T.jump(s, 1, 0.6)
        yield from T.until(s, rising_done, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from T.until(s, gnd, 1, 0, 3)
        yield from run_to(s, 60, 1)
    return sc


def hyper(x, then_dash=True):
    def sc(s):
        yield from settle(s, x - 2.5, 4)
        yield from run_to(s, x, 1)
        yield from T.dash(s, 1, 0, 1)
        yield from T.wait(s, 0.04)
        yield from T.jump(s, 1, 0.6)
        yield from T.wait(s, 0.3)
        if then_dash:
            yield from T.dash(s, 1, 1, 1)
        yield from T.until(s, gnd, 1, 0, 3)
        yield from run_to(s, 60, 1)
    return sc


checks.append(("08", "salto + dash ↑ junto al bloque", run(R["08"], jd_up(14.4))))
checks.append(("08", "salto + dash ↗", run(R["08"], jd_diag(12.0))))
checks.append(("23", "salto + dash ↑ junto al bloque", run(R["23"], jd_up(29.4))))


def s08_static(s):
    yield from settle(s, 8.5)
    yield from T.until(s, lambda q: q.movers[0].state == "pause", 0, 0, 3)
    yield from T.wait(s, 0.2)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 0, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 11.5, 1, 0, 3)
    yield from run_to(s, 30, 1)


checks.append(("11", "engrane quieto arriba + salto + dash", run(R["11"], s08_static)))


def s10_run(s):
    from zona_b import sol13
    gen = sol13(s)
    # repetir la solución pero corriendo bajo el primer aplastador en vez de dash
    yield from T.run.__wrapped__(s) if False else _s10(s)


def _s10(s):
    from plano2 import chimney
    yield from run_to(s, 7.6, 1)
    yield from T.jump(s, 1, 0.6)
    yield from chimney(s, 1, lambda q: feet(q) > 13.6)
    yield from steer(s, 12.4, gnd, 2)
    yield from settle(s, 12.0)
    yield from run_to(s, 19.0, 1)


s = R["13"].make_sim()
try:
    T.run(s, _s10, 10)
except Exception:
    pass
checks.append(("13", "correr bajo el aplastador (debe morir)", not s.dead))


def s24_walljump(s):
    from zona_e import kick_to
    yield from settle(s, 5.0)
    yield from T.jump(s, -1, 0.6)
    yield from kick_to(s, -1, 9.6)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)
    yield from steer(s, 8.0, gnd, 2)
    yield from T.until(s, lambda q: feet(q) > 20.5 and gnd(q), 0, 0, 0.1)


checks.append(("32", "trepar + salto de muro + dash ↑ (sin rebote)", run(R["32"], s24_walljump)))


def s21_jd(s):
    yield from settle(s, 3.6)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 60, 1)


checks.append(("28", "salto + dash desde la repisa", run(R["28"], s21_jd)))



# =============================================================================
# Rediseño: salas nuevas, piezas nuevas y caras B
# =============================================================================
def compose(*ps):
    def f(s):
        for p in ps:
            p(s)
    return f


def no_runes(s):
    orig = s.feet_raw
    s.feet_raw = lambda: {c for c in orig() if c not in "()"}


def no_haste(s):
    orig = s.room.cell
    s.room.cell = lambda cx, cy: "." if s.room.raw(cx, cy) == "k" else orig(cx, cy)


def no_bubbles(s):
    s.bubbles = []


def no_cannons(s):
    s.cannons = []


def no_lowgrav(s):
    s.lowgrav = []


def no_echo(s):
    for m in s.movers:
        if m.kind == "echo":
            m.on_dash = lambda d: None


def no_mirrors(s):
    s.room.rows = [row.replace("/", "#").replace("\\", "#") for row in s.room.rows]


def no_key(s):
    s.keys = []


def no_gong(s):
    s.gongs = []


def no_tech(s):
    s.wavedash = lambda from_air: None
    orig = s.wall_tech
    s.wall_tech = lambda side, from_air: None


def no_armor_kill(s):
    s.armors = [dict(a, alive=True) for a in s.armors]
    orig = s.check_tower
    def ct(t):
        was = s.dashing
        s.dashing = False
        orig(t)
        s.dashing = was
    s.check_tower = ct


new = [
    ("03", "sin runas", no_runes), ("03", "sin senda de prisa", no_haste),
    ("06", "sin portales", no_portals),
    ("09", "sin burbujas", no_bubbles),
    ("15", "sin portales", no_portals), ("15", "sin burbujas", no_bubbles),
    ("16", "sin hyperdash", no_tech),
    ("22", "sin hyperdash", no_tech), ("22", "sin llave", no_key), ("22", "sin derribar centinelas", no_armor_kill),
    ("25", "sin portales", no_portals), ("25", "sin espejos", no_mirrors), ("25", "sin bloque de eco", no_echo),
    ("29", "sin portales ni técnica", compose(no_portals, no_tech)),
    ("34", "sin levedad", no_lowgrav), ("34", "sin cañón", no_cannons),
    ("39", "sin portales ni técnica", compose(no_portals, no_tech)), ("39", "sin gong", no_gong),
    ("AB", "sin senda de prisa", no_haste), ("BB", "sin burbujas", no_bubbles), ("CB", "sin hyperdash", no_tech),
    ("DB", "sin portales", no_portals), ("DB", "sin espejos", no_mirrors), ("EB", "sin cañón", no_cannons),
    ("FB", "sin portales", no_portals),
]
for rid, name, patch in new:
    checks.append((rid, name, run(R[rid], patch=patch)))
# con técnica (permitido): la ruta técnica existe y no usa la mecánica principal
checks.append(("29", "sin portales, con hyperdash (técnica)", run(R["29"], R["29"].fast, patch=no_portals)))
checks.append(("39", "sin portales, con hyperdash (técnica)", run(R["39"], R["39"].fast, patch=no_portals)))
checks.append(("05", "sin viento, con hyperdash", run(R["05"], R["05"].fast, patch=no_wind)))
checks.append(("05", "sin riel", run(R["05"], patch=lambda s: setattr(s, "movers", []))))
checks.append(("05", "sin riel, ruta rápida", run(R["05"], R["05"].fast, patch=lambda s: setattr(s, "movers", []))))


# saltos directos que no deben llegar en las salas nuevas
def jd(x, d=1, dy=0):
    def sc(s):
        yield from settle(s, x, 4)
        yield from T.jump(s, d, 0.6)
        yield from T.until(s, rising_done, d)
        yield from T.dash(s, d, dy, d)
        yield from T.until(s, gnd, d, 0, 3)
        yield from run_to(s, 70, 1)
    return sc


checks.append(("03", "salto + dash sobre el foso final sin runa", run(R["03"], jd(33.3), patch=no_runes)))
checks.append(("16", "salto + dash sobre el foso 1", run(R["16"], jd(12.4), patch=no_tech)))
checks.append(("34", "salto + dash ↗ desde la repisa del cañón", run(R["34"], lambda s: _from34(s), patch=no_cannons)))


def _from34(s):
    from zona_e import sol34
    gen = sol34(s)
    # misma subida de la mitad 1, luego intento sin cañón
    for _ in range(int(3.0 / 0.02)):
        try:
            next(gen)
        except StopIteration:
            break
        yield
        if gnd(s) and s.x > 20.2:
            break
    yield from settle(s, 25.4, 3)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 50, 1)


# ---- puzles: tampoco con técnica. Barrido: hyperdash desde cada punto del piso de entrada + un dash extra
def sweep(room, patch):
    hits = []
    for x10 in range(10, room.w * 10 - 10, 5):
        x = x10 / 10.0
        for extra in (None, (1, 0), (1, 1), (0, 1)):
            def sc(s, x=x, extra=extra):
                yield from run_to(s, x, 1, 4)
                if not gnd(s):
                    return
                yield from T.dash(s, 1, 0, 1)
                yield from T.wait(s, 0.04)
                yield from T.jump(s, 1, 0.6)
                yield from T.wait(s, 0.3)
                if extra:
                    yield from T.dash(s, extra[0], extra[1], 1)
                yield from T.until(s, gnd, 1, 0, 3)
                yield from run_to(s, room.w + 2, 1, 4)
            if run(room, sc, patch=patch, max_t=12):
                hits.append((x, extra))
                return hits
    return hits


for rid in ["12", "19", "24", "25", "26", "28", "DB"]:
    h = sweep(R[rid], no_portals if rid != "12" and rid != "24" else None)
    checks.append((rid, "puzle: barrido de hyperdash (sin portales)", bool(h)))

bad = 0
for rid, name, reached in checks:
    tech = "técnica" in name and "puzle" not in name
    ok = not reached
    tag = "OK " if ok else ("RUTA TÉCNICA (permitida)" if tech else "ATAJO")
    if not ok and not tech:
        bad += 1
    print("%s %s  %s" % (tag, rid, name))
print("SIN ATAJOS" if bad == 0 else "HAY %d ATAJOS" % bad)

# -*- coding: utf-8 -*-
"""Rutas de gemas (opcionales): cada una debe recoger la gema Y salir viva."""
import itertools
import tas as T
import salas
from salas import *
from plano import ROOMS, feet

R = {r.id: r for r in ROOMS}


def try_grid(rid, mk, grid, need_exit=True):
    room = R[rid]
    good = []
    for vals in itertools.product(*grid.values()):
        p = dict(zip(grid.keys(), vals))
        s = room.make_sim()
        try:
            T.run(s, mk(**p), 30)
        except Exception:
            pass
        got = all(g[2] for g in s.gems)
        if got and not s.dead and (s.exited or not need_exit):
            good.append(p)
    return good


def g04(jx, a, dx):
    def sc(s):
        yield from jump_at(s, jx, 1, 0.6)
        yield from T.wait(s, a)
        yield from T.dash(s, dx, 1, 1)
        yield from T.until(s, gnd, 1, 0, 3)
        yield from run_to(s, 25, 1)
    return sc


def g_niche(rid, pre, side_wall_x_dir, lo, hi, after):
    pass


def g06(lo, w):
    def sc(s):
        yield from run_to(s, 10.6, 1)
        yield from T.jump(s, 1, 0.6)
        yield from climb(s, 1, lambda q: touching(q) and q.x < 10.5 and lo < feet(q) < lo + 1.2)
        yield from T.hold(s, -1, 0, w)
        yield from T.until(s, gnd, -1, 0, 1)
        yield from T.hold(s, 0, 0, 0.1)
        yield from T.jump(s, 1, 0.6)
        yield from climb(s, 1, lambda q: feet(q) > 18.5 and touching(q) and q.x > 11)
        yield from climb_out(s, 1, 22)
        yield from run_to(s, 25, 1)
    return sc


def g08(lo, w):
    def sc(s):
        yield from jump_at(s, 4.3, 1, 0.6)
        yield from T.until(s, rising_done, 1)
        yield from T.dash(s, 1, 0, 1)
        yield from climb(s, 1, lambda q: touching(q) and q.x < 9 and lo < feet(q) < lo + 1.2)
        yield from T.hold(s, -1, 0, w)
        yield from T.until(s, gnd, -1, 0, 1)
        yield from T.hold(s, 0, 0, 0.1)
        yield from T.jump(s, 1, 0.6)
        yield from climb(s, 1, lambda q: feet(q) > 17.0)
        yield from kick_up_single(s, 1, lambda q: feet(q) > 24.3)
        yield from T.until(s, gnd, 1, 0, 3)
        yield from run_to(s, 25, 1)
    return sc


def g13(a, dx, dy):
    def sc(s):
        yield from jump_at(s, 3.5, 1, 0.15); yield from steer(s, 7.5, gnd)
        yield from jump_at(s, 7.5, 1, 0.35); yield from steer(s, 11.9, gnd)
        yield from jump_at(s, 12.6, 1, 0.15); yield from steer(s, 16.5, gnd)
        yield from jump_at(s, 16.5, 1, 0.6)
        yield from T.wait(s, a)
        yield from T.dash(s, dx, dy, 1)
        yield from steer(s, 22.9, gnd)
        yield from jump_at(s, 23.6, 1, 0.6)
        yield from T.until(s, rising_done, 1)
        yield from T.dash(s, 1, 0, 1)
        yield from T.until(s, gnd, 1, 0, 3)
        yield from run_to(s, 37, 1)
    return sc


def g18(a, dx, jx):
    def sc(s):
        yield from run_to(s, 5.3, 1)
        yield from T.hold(s, 0, 0, 0.15)
        yield from T.fire(s, "blue", 3.5, 4.95)
        yield from T.fire(s, "orange", 19.5, 14.05)
        yield from T.until(s, lambda q: q.teleports > 0, -1, 0, 2)
        yield from steer(s, 19.5, gnd)
        yield from T.hold(s, 0, 0, 0.1)
        yield from T.jump(s, 1, 0.1)
        yield from T.wait(s, 0.1)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 23.5, gnd)
        yield from jump_at(s, jx, 1, 0.6)
        yield from T.wait(s, a)
        yield from T.dash(s, dx, 1, 1)
        yield from steer(s, 30.0, gnd)
        yield from run_to(s, 33, 1)
    return sc


def g23(k):
    def sc(s):
        yield from jump_at(s, 4.4, 1, 0.6)
        yield from kick_up_single(s, 1, lambda q: touching(q) and feet(q) > k)
        yield from climb(s, 1, lambda q: feet(q) > 15.5 and touching(q) and q.x > 9)
        yield from climb_out(s, 1, 20, land_x=12.0)
        yield from steer(s, 12.0, lambda q: abs(q.x - 12.0) < 0.15 and abs(q.vx) < 0.3, 2)
        yield from T.jump(s, 1, 0.3)
        yield from T.until(s, lambda q: q.x > 13.2, 1, 0, 2)
        s.inp.mx = 0
        yield from T.wait(s, 0.12)
        yield from T.fire(s, "blue", s.x, 2.95)
        yield from T.wait(s, 0.2)
        yield from T.fire(s, "orange", 21.5, 7.95)
        yield from steer(s, 14.5, lambda q: q.teleports > 0, 3)
        yield from T.until(s, rising_done, 0, 0, 3)
        yield from T.dash(s, 1, 1, 1)
        yield from T.until(s, gnd, 1, 0, 3)
        yield from run_to(s, 33, 1)
    return sc


if __name__ == "__main__":
    print("04", try_grid("04", g04, {"jx": [5.0, 5.5, 6.0], "a": [0.05, 0.1, 0.15, 0.2, 0.25, 0.3], "dx": [0, 1]})[:4])
    print("06", try_grid("06", g06, {"lo": [12.4, 12.8, 13.2, 13.6], "w": [0.1, 0.2, 0.3]})[:4])
    print("08", try_grid("08", g08, {"lo": [10.4, 10.8, 11.2, 11.6, 12.0, 12.4], "w": [0.1, 0.2, 0.3]})[:4])
    print("13", try_grid("13", g13, {"a": [0.05, 0.1, 0.15, 0.2, 0.25, 0.3], "dx": [0, 1], "dy": [1]})[:4])
    print("18", try_grid("18", g18, {"a": [0.0, 0.1, 0.2, 0.3], "dx": [0, 1], "jx": [23.6]})[:4])
    print("23", try_grid("23", g23, {"k": [8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12.0]})[:4])

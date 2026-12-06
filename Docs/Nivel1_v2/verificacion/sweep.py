# -*- coding: utf-8 -*-
"""Barrido de parámetros: prueba variantes de una solución y reporta la ventana que funciona."""
import itertools
import tas as T


def sweep(room, make_solution, grids):
    keys = list(grids.keys())
    good = []
    for vals in itertools.product(*[grids[k] for k in keys]):
        p = dict(zip(keys, vals))
        s = room.make_sim()
        try:
            T.run(s, make_solution(**p), 30)
        except Exception:
            pass
        if s.exited and not s.dead:
            good.append(p)
    return good

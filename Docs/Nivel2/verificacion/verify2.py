# -*- coding: utf-8 -*-
"""Verifica todas las salas: la solución de cada una llega viva a la salida (camino principal y caras B),
recoge su gema o cascabel y sus campanillas; las rutas técnicas opcionales también se verifican.
Uso: python3 verify2.py [zona|sala ...]"""
import sys
import tas as T
import plano2
from plano2 import ROOMS

plano2.load_all()
only = sys.argv[1:]


def play(r, script):
    s = r.make_sim()
    try:
        T.run(s, script, 60)
        err = ""
    except Exception as e:
        err = str(e)
    return s, err


ok_all = True
for r in ROOMS:
    if only and r.id not in only and r.zone not in only:
        continue
    s, err = play(r, r.solution)
    gems = sum(1 for g in s.gems if g[2])
    rush_ok = all(x["done"] for x in s.rushes)
    good = s.exited and not s.dead and gems == len(s.gems) and rush_ok
    ok_all &= good
    ev = sorted(set(e[0] for e in s.events if e[0] not in ("dash", "campanillas-tarde", "gong-lento")))
    tag = "cara B " if r.optional else ""
    print("%s %-3s %s%-28s t=%5.2fs portales=%d gemas=%d/%d%s %s %s%s" % (
        "OK " if good else "FALLA", r.id, tag, r.name, s.t, s.teleports, gems, len(s.gems),
        " campanillas" if s.rushes and rush_ok else "", ",".join(ev), s.death_reason, (" | " + err) if err else ""))
    if r.fast:
        f, err = play(r, r.fast)
        good = f.exited and not f.dead
        ok_all &= good
        print("    %s ruta técnica: %s  t=%5.2fs %s%s" % ("OK " if good else "FALLA", r.fast_note, f.t, f.death_reason,
                                                       (" | " + err) if err else ""))
print("TODO OK" if ok_all else "HAY FALLAS")

# -*- coding: utf-8 -*-
"""Verificador de rutas principales y geometría del Nivel 2: La Torre."""
import sys
import tas as T
import salas  # noqa: F401  (registra las salas)
from plano import ROOMS, validate_layout

only = sys.argv[1:]
ok_all = True

layout, errors = validate_layout(ROOMS)
if errors:
    ok_all = False
    print("ERRORES DE GEOMETRIA / ENCADENADO:")
    for e in errors:
        print("  -", e)
else:
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    print("GEOMETRIA OK: %d salas, 0 traslapes, dimensiones torre = %dx%d tiles (X:[%d,%d] Y:[%d,%d])" % (
        len(ROOMS), max(xs1) - min(xs0), max(ys1) - min(ys0), min(xs0), max(xs1), min(ys0), max(ys1)
    ))

for r in ROOMS:
    if only and r.id not in only:
        continue
    s = r.make_sim()
    try:
        T.run(s, r.solution, 60)
        err = ""
    except Exception as e:
        err = str(e)
    gems = sum(1 for g in s.gems if g[2])
    armors_defeated = sum(1 for a in s.armors if not a.alive)
    status = "OK " if s.exited and not s.dead else "FALLA"
    if status != "OK ":
        ok_all = False
    print("%s %s %-24s t=%5.2fs  portales=%d  armaduras=%d/%d  gemas=%d/%d  %s%s" % (
        status, r.id, r.name, s.t, s.teleports,
        armors_defeated, len(s.armors), gems, len(s.gems),
        s.death_reason, (" | " + err) if err else ""
    ))

print("TODO OK" if ok_all else "HAY FALLAS")
sys.exit(0 if ok_all else 1)

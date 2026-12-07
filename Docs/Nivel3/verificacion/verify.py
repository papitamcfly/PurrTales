# -*- coding: utf-8 -*-
"""Verificador de rutas principales, Boss Fight (Sala 19) y geometría 2D del Nivel 3: La Fortaleza (20 salas)."""
import sys
import tas as T
import salas  # noqa: F401
from plano import ROOMS, validate_layout

only = sys.argv[1:]
ok_all = True

layout, errors = validate_layout(ROOMS)
if errors:
    if only:
        # Durante pruebas parciales filtradas, advertir solamente traslapes/continuidad
        real_errs = [e for e in errors if not e.startswith("Se requieren exactamente 10 gemas")]
    else:
        real_errs = errors
    if real_errs:
        ok_all = False
        print("ERRORES DE GEOMETRIA / ENCADENADO:")
        for e in real_errs:
            print("  -", e)
if not errors or (only and not [e for e in errors if not e.startswith("Se requieren")]):
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    print("GEOMETRIA OK: %d salas, 0 traslapes, dimensiones fortaleza = %dx%d tiles (X:[%d,%d] Y:[%d,%d])" % (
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
    skulls_k = sum(1 for k in s.skulls if not k[2])
    boss_ok = (s.boss is None) or s.boss.defeated
    status = "OK " if (s.exited and not s.dead and boss_ok) else "FALLA"
    if status != "OK ":
        ok_all = False
    boss_str = "  boss=%d/%d" % (s.boss.hits, len(s.boss.phases)) if s.boss is not None else ""
    print("%s %s %-26s t=%5.2fs  port=%d  K=%d/%d  O=%d  E=%d  G=%d/%d%s  %s%s" % (
        status, r.id, r.name, s.t, s.teleports,
        skulls_k, len(s.skulls), len(s.orbs), len(s.conduits),
        gems, len(s.gems), boss_str,
        s.death_reason, (" | " + err) if err else ""
    ))

print("TODO OK" if ok_all else "HAY FALLAS")
sys.exit(0 if ok_all else 1)

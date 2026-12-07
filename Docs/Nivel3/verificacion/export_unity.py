# -*- coding: utf-8 -*-
"""
Exporta las 20 salas del Nivel 3: La Fortaleza (v2) al formato JSON con coordenadas 2D (originX, originTop)
y metadatos de orbes, conductos y fases del jefe, listo para construir Nivel3_Fortaleza.unity en Fase 2.
NOTA: En la Fase 1 (planos) escribe únicamente dentro de Docs/Nivel3/ sin modificar Assets/.
"""
import json
import os
import salas  # noqa: F401
from plano import ROOMS, ZONES, validate_layout

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(BASE_DIR, "..", "Nivel3_Salas_Unity.json"))

layout, errors = validate_layout(ROOMS)
if errors:
    raise RuntimeError("Errores de geometría:\n" + "\n".join(errors))

rooms = []
for r in ROOMS:
    ox, otop = layout[r.id]
    rooms.append({
        "id": r.id,
        "name": r.name,
        "zone": r.zone,
        "zoneName": ZONES[r.zone],
        "kind": r.kind,
        "width": r.w,
        "height": r.h,
        "originX": ox,
        "originTop": otop,
        "entry": list(r.entry),
        "exit": list(r.exit),
        "portalGunUnlockedAtStart": True,
        "orbs": [
            {"c0": c0, "r0": r0, "c1": c1, "r1": r1, "speed": sp, "phase": ph}
            for (c0, r0, c1, r1, sp, ph) in r.orb_specs
        ],
        "conduits": [
            {"cells": [list(cell) for cell in cells], "onSeconds": on_t, "offSeconds": off_t, "phase": ph}
            for (cells, on_t, off_t, ph) in r.conduit_specs
        ],
        "bossPhases": [list(p) for p in r.boss_phases] if r.boss_phases else [],
        "rows": r.ascii(),
    })

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({
        "level": 3,
        "title": "La Fortaleza",
        "portalGunUnlockedAtStart": True,
        "totalGems": 10,
        "rooms": rooms,
    }, f, ensure_ascii=False, indent=1)

print("OK export_unity:", len(rooms), "salas ->", OUT)

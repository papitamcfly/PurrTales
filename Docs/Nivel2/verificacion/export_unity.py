# -*- coding: utf-8 -*-
"""
Exporta las 20 salas del Nivel 2: La Torre al formato JSON con coordenadas 2D (originX, originTop)
listo para importar en Unity en la Fase 2.
NOTA: En la Fase 1 (planos) escribe únicamente dentro de Docs/Nivel2/ sin modificar Assets/.
"""
import json
import os
import salas  # noqa: F401
from plano import ROOMS, ZONES, validate_layout

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(BASE_DIR, "..", "Nivel2_Salas_Unity.json"))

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
        "rows": r.ascii(),
    })

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"level": 2, "title": "La Torre", "rooms": rooms}, f, ensure_ascii=False, indent=1)

print("OK export_unity:", len(rooms), "salas ->", OUT)

# -*- coding: utf-8 -*-
"""Exporta las salas al formato que lee el constructor del Nivel 1 en Unity."""
import json, os
import salas  # noqa
from objetos import OBJETOS
from plano import ROOMS, ZONES

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Assets", "_Juego", "Levels", "Nivel1", "Nivel1_Salas.json")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# Encadenar: la salida de cada sala coincide con la entrada de la siguiente (mismas filas de piso).
pos, prev = {}, None
for r in ROOMS:
    if prev is None:
        pos[r.id] = (0, 0)
    else:
        px, py = pos[prev.id]
        pos[r.id] = (px + prev.w, py + prev.exit[1] - r.entry[1])
    prev = r

rooms = []
for r in ROOMS:
    x, y = pos[r.id]
    rooms.append({
        "id": r.id, "name": r.name, "zone": r.zone, "zoneName": ZONES[r.zone], "kind": r.kind,
        "width": r.w, "height": r.h,
        "originX": x, "originTop": -y,          # mundo: esquina superior izquierda (y hacia arriba)
        "rows": r.ascii(),
        "objects": OBJETOS.get(r.id, []),
    })
json.dump({"level": 1, "title": "Grutas", "rooms": rooms}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(rooms), "salas", OUT)

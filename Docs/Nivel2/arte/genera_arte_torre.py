# -*- coding: utf-8 -*-
"""Genera todo el arte nuevo de la Torre (Nivel 2 rediseñado) dentro del proyecto:

  Assets/_Juego/Art/Purr-tales/Nivel2_Torre/Interior/     fondos parallax de interior por zona (3 capas) + utilería animada
  Assets/_Juego/Art/Purr-tales/Nivel2_Torre/Piezas_v2/    Existentes_v2 (más cuadros y avisos) y Nuevas (12 elementos)

Cada PNG lleva al lado su <nombre>_reglas.json (tamaño de cuadro, número de cuadros, duraciones, etiquetas, pivote y
píxeles por unidad = 16). No se escriben .meta: Unity los genera al importar.
Uso:  python3 genera_arte_torre.py      (requiere Python 3 y Pillow)
"""
import json
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arte_lib as L
import fondos_interior
import piezas

REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(REPO, "Assets", "_Juego", "Art", "Purr-tales")
OUT = os.path.join(ART, "Nivel2_Torre")


FONT = None
CHARS = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚ0123456789.,:!¡?¿-+/()%'x "


def label(img, s, x, y, color=(220, 214, 232, 255)):
    global FONT
    if FONT is None:
        FONT = Image.open(os.path.join(ART, "UI", "UI_Fuente_5x7.png")).convert("RGBA")
    for i, ch in enumerate(s.upper()):
        if ch not in CHARS or ch == " ":
            continue
        k = CHARS.index(ch)
        g = FONT.crop(((k % 16) * 6, (k // 16) * 10, (k % 16) * 6 + 6, (k // 16) * 10 + 10))
        col = Image.new("RGBA", g.size, color)
        col.putalpha(g.split()[3])
        img.alpha_composite(col, (x + i * 6, y))


def contact_sheet(paths, out, scale=2, bg=(52, 46, 72, 255), width=1400):
    ims = [(p, Image.open(p).convert("RGBA")) for p in paths]
    rows, cur, x, h = [], [], 0, 0
    for p, im in ims:
        w = max(im.width * scale, len(os.path.basename(p)) * 6) + 12
        if x + w > width and cur:
            rows.append((cur, h))
            cur, x, h = [], 0, 0
        cur.append((p, im))
        x += w
        h = max(h, im.height * scale + 28)
    if cur:
        rows.append((cur, h))
    H = sum(h for _, h in rows) + 10
    sheet = Image.new("RGBA", (width, H), bg)
    y = 6
    for row, h in rows:
        x = 6
        for p, im in row:
            big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            sheet.alpha_composite(big, (x, y + 16))
            label(sheet, os.path.basename(p)[:-4].replace("N2_", "").replace("_", " "), x, y + 3)
            x += max(big.width, len(os.path.basename(p)) * 6) + 12
        y += h
    sheet.save(out)
    return sheet


def main():
    fondos_interior.build(OUT + "/Interior")
    piezas.build(OUT + "/Piezas_v2", ART)
    idx = []
    for e in L.INDEX:
        rel = os.path.relpath(e["png"], REPO).replace(os.sep, "/")
        idx.append({"png": rel, "cuadro": e["cuadro"], "cuadros": e["cuadros"], "notas": e["notas"]})
    json.dump({"titulo": "Arte de la Torre v2 (Nivel 2 rediseñado)", "pixeles_por_unidad": 16, "filtro": "Point",
               "piezas": idx}, open(OUT + "/N2_Arte_v2_indice.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    prev = os.path.join(HERE, "previas")
    os.makedirs(prev, exist_ok=True)
    ex = sorted(p for p in (e["png"] for e in L.INDEX) if "Existentes_v2" in p)
    nu = sorted(p for p in (e["png"] for e in L.INDEX) if "Nuevas" in p)
    it = sorted(p for p in (e["png"] for e in L.INDEX) if "Interior" in p and "_Int_" in p and "Muro" not in p
                and "Galeria" not in p and "Primer" not in p and "Polvo" not in p)
    contact_sheet(ex, prev + "/Arte_Existentes_v2.png", 3)
    contact_sheet(nu, prev + "/Arte_Elementos_Nuevos.png", 3)
    contact_sheet(it, prev + "/Arte_Utileria_Interior.png", 3)
    # fondos por zona, capas compuestas
    z_ims = []
    for z in "ABCDEF":
        im = Image.new("RGBA", (320, 180))
        for l in ("1_Muro_Lejano", "2_Galeria_Media", "3_Primer_Plano"):
            im.alpha_composite(Image.open("%s/Interior/N2_Int_%s_%s.png" % (OUT, z, l)))
        z_ims.append(im)
    g = Image.new("RGBA", (640 + 6, 540 + 12), (20, 14, 38, 255))
    for i, im in enumerate(z_ims):
        g.alpha_composite(im, ((i % 2) * 326, (i // 2) * 186))
    g.resize((g.width * 2, g.height * 2), Image.NEAREST).save(prev + "/Fondos_Interior_Zonas.png")
    print("arte: %d hojas" % len(L.INDEX))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Muestra la sala y la ruta que encuentra el buscador sin una pieza.  Uso: python3 ver.py SALA "pieza" [tecnica]"""
import sys
import busca
import plano2
plano2.load_all()
rid, piece = sys.argv[1], sys.argv[2]
basic = len(sys.argv) < 4
r = [x for x in plano2.ROOMS if x.id == rid][0]
for i, row in enumerate(r.ascii()):
    print("%2d %s" % (i, row))
print(r.ents)
patch = None
for n, p in busca.helpers(r):
    if n == piece:
        patch = p
ok, path = busca.search(r, patch, basic=basic, want_path=True)
print("sale sin", piece, ok)
if ok:
    for p in path:
        print("  ", p[0], "→ x=%.1f fila≈%.1f" % (p[1], r.h - p[2]))

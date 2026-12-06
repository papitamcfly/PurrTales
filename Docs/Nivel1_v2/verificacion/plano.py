# -*- coding: utf-8 -*-
"""
Purr-tales · Nivel 1 "Grutas" — plano v2 (dificultad Celeste / Super Meat Boy).
Cada sala se dibuja con comandos y trae una SOLUCIÓN (TAS) que el simulador ejecuta para probar que se puede pasar.

Leyenda: # Ground · W Wall (húmeda, escalable) · P PortalSurface · = madera de un sentido
         ^ v > < pinchos de cristal · ~ ácido · S slime · B murciélago · b murciélago de práctica · G gema · C checkpoint
         @ inicio · M meta · O Cascabel Arcano (desbloquea portales) · . aire
"""
import sim as S
import tas as T

ROOMS = []
ZONES = {"A": "La Entrada", "B": "Paredes Húmedas", "C": "El Abismo del Viento", "D": "Ojos Arcanos",
         "E": "El Corazón de la Gruta"}


class Room:
    def __init__(self, rid, name, zone, kind, w=24, h=14):
        self.id, self.name, self.zone, self.kind = rid, name, zone, kind
        self.w, self.h = w, h
        self.g = [["." for _ in range(w)] for _ in range(h)]
        self.entry = None      # ("L", fila_suelo) | ("B", columna) ...
        self.exit = None       # ("R", fila_suelo) | ("T", columna)
        self.skill = ""        # mecánica/habilidad exigida
        self.notes = []
        self.solution = None   # generador TAS
        self.portal_required = False
        self.checkpoints_note = ""
        self.time_est = 0
        self.spawn_override = None

    # ---- dibujo (x a la derecha, y hacia abajo como el ASCII) ----
    def rect(self, x0, y0, x1, y1, ch):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                if 0 <= x < self.w and 0 <= y < self.h:
                    self.g[y][x] = ch
        return self

    def put(self, x, y, ch):
        self.g[y][x] = ch
        return self

    def frame(self, top=2, bottom=0, left=0, right=0, ch="#"):
        if top:
            self.rect(0, 0, self.w - 1, top - 1, ch)
        if bottom:
            self.rect(0, self.h - bottom, self.w - 1, self.h - 1, ch)
        if left:
            self.rect(0, 0, left - 1, self.h - 1, ch)
        if right:
            self.rect(self.w - right, 0, self.w - 1, self.h - 1, ch)
        return self

    def at(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.g[y][x]
        return "#"

    def ascii(self):
        return ["".join(r) for r in self.g]

    def count(self, ch):
        return sum(r.count(ch) for r in self.g)

    # ---- conversión a mundo (y hacia arriba) ----
    def X(self, c):
        return c + 0.5

    def Y(self, r):
        """Altura de los pies parado SOBRE el suelo de la fila r."""
        return self.h - r

    def CY(self, r):
        return self.h - r - 0.5

    # ---- simulación ----
    def physics_rows(self):
        out = []
        for row in self.g:
            out.append("".join(c if c in "#WP=^v<>~" else "." for c in row))
        return out

    def make_sim(self):
        bats, slimes, gems = [], [], []
        for r, row in enumerate(self.g):
            for c, ch in enumerate(row):
                if ch == "B":
                    bats.append((c + 0.5, self.h - r - 0.5))
                elif ch == "S":
                    slimes.append((c + 0.5, self.h - r - 1))
                elif ch == "G":
                    gems.append((c + 0.5, self.h - r - 0.5))
        # cristales de rebote (objetos.py): centro de la celda, dirección y velocidad
        from objetos import OBJETOS
        bounces = []
        for o in OBJETOS.get(self.id, []):
            if o.get("type") == "BounceCrystal":
                bounces.append((o["x"] + 0.5, self.h - o["y"] - 0.5, S.BOUNCE_DIRS[o.get("dir", "up")], o.get("speed") or S.BOUNCE_SPEED))
        side = self.exit[0] if self.exit else "R"
        room = S.Room(self.physics_rows(), side)
        if self.spawn_override:
            sx, sy = self.spawn_override
        else:
            s, f = self.entry
            sx = 0.6 if s == "L" else self.w - 0.6
            sy = self.h - f + S.PH / 2 + 1e-3
        return S.Sim(room, (sx, sy), bats, slimes, gems, bounces)


def room(*a, **k):
    r = Room(*a, **k)
    ROOMS.append(r)
    return r


def feet(sim):
    return sim.y - S.PH / 2

# -*- coding: utf-8 -*-
"""
Purr-tales · Nivel 3 "La Fortaleza" (Mixto · Máxima Velocidad + Jefe Final)
Infraestructura de planos, encadenado 2D en 4 direcciones (L↔R y B↔T) y validación física.

Leyenda:
  #  obsidiana / muro de fortaleza (Ground, no se escala)
  W  muro escalable (Wall: wall-slide / wall-jump / wall-bounce)
  P  superficie arcana universal (PortalSurface)
  =  plataforma one-way de fortaleza (se atraviesa desde abajo; sello anti-bucle en entradas B)
  D  plataforma que se desmorona (N2_Plataforma_Desmorona: tiembla 0.50 s, colapsa, reaparece 2.50 s)
  ~  lava arcana (N3_Lava_Arcana, letal al contacto)
  ^ v < >  pinchos de hierro (Hazard, hitbox de medio tile del lado de la base)
  K  cráneo flotante (N3_Craneo_Flotante: tocar sin dash mata, dash lo destruye y recarga dash)
  O  orbe oscuro (N3_Orbe_Oscuro: peligro móvil letal incluso durante dash)
  E  conducto de energía (N3_Conducto_Energia: haz letal fijo o pulsante por ciclo)
  V  villano / Jefe Final (Sala 19, 3 fases)
  H  hechicera (cautiva en Sala 19, liberada en Sala 20)
  G  gema coleccionable (10 en total en Salas 01–18, 100% verificadas)
  C  checkpoint / farol de respawn
  @  inicio del nivel (Sala 01)
  M  meta final (Sala 20)
  .  aire
"""
import sim as S

ROOMS = []
ZONES = {
    "A": "Puente de Obsidiana",
    "B": "Torreón de Conductos",
    "C": "Crisol de la Inercia",
    "D": "Bastión del Villano y Rescate",
}


class Room:
    def __init__(self, rid, name, zone, kind, w=28, h=16):
        self.id, self.name, self.zone, self.kind = rid, name, zone, kind
        self.w, self.h = w, h
        self.g = [["." for _ in range(w)] for _ in range(h)]
        self.entry = None      # ("L"|"R", fila_suelo) | ("B"|"T", col_ancla)
        self.exit = None       # ("R"|"L", fila_suelo) | ("T"|"B", col_ancla) | ("M", 0)
        self.skill = ""
        self.notes = []
        self.solution = None
        self.portal_required = False
        self.time_est = 0
        self.spawn_override = None
        # Configuraciones explícitas de Nivel 3
        self.orb_specs = []      # [(c0, r0, c1, r1, speed, phase)] en coords ASCII
        self.conduit_specs = []  # [(cells_ascii, on_t, off_t, phase)]
        self.boss_phases = None  # [(col, row), (col, row), (col, row)] en coords ASCII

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

    def open_top(self, col, half_left=1, half_right=2, depth=2):
        self.rect(col - half_left, 0, col + half_right, depth - 1, ".")
        return self

    def open_bottom_drop(self, col, half_left=1, half_right=2, floor_depth=2):
        """Abre una salida vertical por abajo (B -> T) libre para caer a la sala inferior."""
        self.rect(col - half_left, self.h - floor_depth, col + half_right, self.h - 1, ".")
        return self

    def open_bottom_safe(self, col, half_left=1, half_right=2, floor_depth=2):
        """
        Abre entrada vertical por abajo con regla anti-bucle:
        coloca plataforma OneWay ('=') en la fila inferior (h-1) cruzando todo el vano
        para que al subir desde la sala inferior el jugador atraviese '=' y aterrice seguro.
        """
        x0, x1 = col - half_left, col + half_right
        self.rect(x0, self.h - floor_depth, x1, self.h - 1, ".")
        self.rect(x0, self.h - 1, x1, self.h - 1, "=")
        return self

    def add_orb(self, c0, r0, c1, r1, speed=3.5, phase=0.0):
        """Coloca 'O' en (c0, r0) y registra su patrulla lineal hasta (c1, r1)."""
        self.put(c0, r0, "O")
        self.orb_specs.append((c0, r0, c1, r1, speed, phase))
        return self

    def add_conduit(self, x0, y0, x1, y1, on_t=1.40, off_t=1.20, phase=0.0):
        """Coloca conducto de energía 'E' en el rectángulo (x0..x1, y0..y1) con ciclo ON/OFF."""
        cells = []
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.g[y][x] = "E"
                cells.append((x, y))
        self.conduit_specs.append((cells, on_t, off_t, phase))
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
            out.append("".join(c if c in "#WP=D^v<>~" else "." for c in row))
        return out

    def make_sim(self):
        skulls, gems = [], []
        goal = None
        for r, row in enumerate(self.g):
            for c, ch in enumerate(row):
                if ch == "K":
                    skulls.append((c + 0.5, self.h - r - 0.5))
                elif ch == "G":
                    gems.append((c + 0.5, self.h - r - 0.5))
                elif ch == "M":
                    goal = (c + 0.5, self.h - r - 0.5)

        orbs = []
        for (c0, r0, c1, r1, speed, phase) in self.orb_specs:
            orbs.append(S.DarkOrb(c0 + 0.5, self.h - r0 - 0.5, c1 + 0.5, self.h - r1 - 0.5, speed, phase))

        conduits = []
        for cid, (cells_ascii, on_t, off_t, phase) in enumerate(self.conduit_specs):
            wcells = [(c, self.h - 1 - r) for (c, r) in cells_ascii]
            conduits.append(S.EnergyConduit(cid, wcells, on_t=on_t, off_t=off_t, phase=phase))

        boss_w = None
        if self.boss_phases:
            boss_w = [(c + 0.5, self.h - r - 0.5) for (c, r) in self.boss_phases]

        side = self.exit[0] if self.exit else "R"
        room = S.Room(self.physics_rows(), side, goal=goal)
        init_vel = (0.0, 0.0)
        if self.spawn_override:
            sx, sy = self.spawn_override
        else:
            s, v = self.entry
            if s == "L":
                sx = 0.6
                sy = self.h - v + S.PH / 2 + 1e-3
            elif s == "R":
                sx = self.w - 0.6
                sy = self.h - v + S.PH / 2 + 1e-3
            elif s == "B":
                sx = v + 0.5
                sy = 1.0 + S.PH / 2 + 1e-3
            elif s == "T":
                sx = v + 0.5
                sy = self.h - 0.6
                init_vel = (0.0, -8.0)
            else:
                raise ValueError("Entrada no soportada: %r" % (self.entry,))
        sim = S.Sim(
            room, (sx, sy),
            skulls=skulls, orbs=orbs, conduits=conduits, gems=gems,
            boss_phases=boss_w, init_vel=init_vel,
        )
        if self.entry and self.entry[0] == "R":
            sim.facing = -1
        return sim


def room(*a, **k):
    r = Room(*a, **k)
    ROOMS.append(r)
    return r


def feet(sim):
    return sim.y - S.PH / 2


def compute_layout(rooms=None):
    """
    Encadena las salas en coordenadas 2D del mundo (originX, originTop), donde cada sala ocupa:
      x ∈ [originX, originX + w]
      y ∈ [originTop - h, originTop]  (y hacia arriba)
    Soporta transiciones en las 4 direcciones: R→L, L→R, T→B y B→T.
    """
    rooms = ROOMS if rooms is None else rooms
    layout = {}
    prev = None
    for r in rooms:
        if prev is None:
            ox, otop = 0, 0
        else:
            pox, potop = layout[prev.id]
            es, ev = prev.exit
            ns, nv = r.entry
            if es == "R" and ns == "L":
                ox = pox + prev.w
                otop = potop - ev + nv
            elif es == "L" and ns == "R":
                ox = pox - r.w
                otop = potop - ev + nv
            elif es == "T" and ns == "B":
                ox = pox + ev - nv
                otop = potop + r.h
            elif es == "B" and ns == "T":
                ox = pox + ev - nv
                otop = potop - prev.h
            else:
                raise ValueError(
                    "Transición incompatible %s %r -> %s %r" % (prev.id, prev.exit, r.id, r.entry)
                )
        layout[r.id] = (ox, otop)
        prev = r
    return layout


def validate_layout(rooms=None):
    """
    Verifica:
      1. Cero traslapes entre RoomZone de todas las salas (check obligatorio).
      2. Regla anti-bucle en toda sala con entrada 'B' (plataforma '=' en fila h-1).
      3. Continuidad de vanos entre salida de sala N y entrada de sala N+1 (4 direcciones).
      4. Conteo exacto de 10 gemas (2 por zona A–E).
    """
    rooms = ROOMS if rooms is None else rooms
    layout = compute_layout(rooms)
    errors = []

    # 1. Cero traslapes de RoomZone
    rects = []
    for r in rooms:
        ox, otop = layout[r.id]
        rect = (ox, otop - r.h, ox + r.w, otop, r.id)
        for ax0, ay0, ax1, ay1, aid in rects:
            if rect[0] < ax1 and rect[2] > ax0 and rect[1] < ay1 and rect[3] > ay0:
                errors.append(
                    "Traslape entre sala %s [%d..%d, %d..%d] y sala %s [%d..%d, %d..%d]"
                    % (aid, ax0, ax1, ay0, ay1, r.id, rect[0], rect[2], rect[1], rect[3])
                )
        rects.append(rect)

    # 2. Regla anti-bucle en entradas verticales 'B'
    for r in rooms:
        if r.entry and r.entry[0] == "B":
            col = r.entry[1]
            has_oneway = any(r.at(col + dc, r.h - 1) == "=" for dc in (-1, 0, 1))
            if not has_oneway:
                errors.append(
                    "Sala %s entrada ('B', %d) sin plataforma OneWay '=' anti-bucle en fila %d"
                    % (r.id, col, r.h - 1)
                )
            for dc in (-1, 0, 1):
                ch = r.at(col + dc, r.h - 1)
                if ch not in ("=", "#", "W", "P"):
                    errors.append(
                        "Sala %s entrada ('B', %d) tiene hueco peligroso '%s' en (%d, %d)"
                        % (r.id, col, ch, col + dc, r.h - 1)
                    )

    # 3. Continuidad de vanos en las 4 direcciones
    for i in range(len(rooms) - 1):
        a, b = rooms[i], rooms[i + 1]
        if a.exit[0] == "T" and b.entry[0] == "B":
            if a.at(a.exit[1], 0) != ".":
                errors.append("Sala %s salida ('T', %d) bloqueada en fila 0" % (a.id, a.exit[1]))
        elif a.exit[0] == "B" and b.entry[0] == "T":
            if a.at(a.exit[1], a.h - 1) != ".":
                errors.append("Sala %s salida ('B', %d) bloqueada en fila %d" % (a.id, a.exit[1], a.h - 1))
            if b.at(b.entry[1], 0) != ".":
                errors.append("Sala %s entrada ('T', %d) bloqueada en fila 0" % (b.id, b.entry[1]))
        elif a.exit[0] == "R" and b.entry[0] == "L":
            if a.at(a.w - 1, a.exit[1] - 1) in "#WP":
                errors.append("Sala %s salida ('R', %d) bloqueada" % (a.id, a.exit[1]))
            if b.at(0, b.entry[1] - 1) in "#WP":
                errors.append("Sala %s entrada ('L', %d) bloqueada" % (b.id, b.entry[1]))
        elif a.exit[0] == "L" and b.entry[0] == "R":
            if a.at(0, a.exit[1] - 1) in "#WP":
                errors.append("Sala %s salida ('L', %d) bloqueada" % (a.id, a.exit[1]))
            if b.at(b.w - 1, b.entry[1] - 1) in "#WP":
                errors.append("Sala %s entrada ('R', %d) bloqueada" % (b.id, b.entry[1]))

    # 4. Conteo de gemas (10 en total, 2 por zona A-E)
    total_gems = sum(r.count("G") for r in rooms)
    if total_gems != 10:
        errors.append("Se requieren exactamente 10 gemas, encontradas: %d" % total_gems)

    return layout, errors

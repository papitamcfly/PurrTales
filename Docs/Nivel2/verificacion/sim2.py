# -*- coding: utf-8 -*-
"""
Simulador de la Torre (Nivel 2). Extiende sim.py (física del gato, dash y portales del Nivel 1) con:

  · técnica avanzada del PlayerDash real: wavedash / hyperdash y wall wavedash / WALL BOUNCE (jump-cancel)
  · reloj global de la torre (campana 1.2 s, medio golpe 0.6 s)
  · tiles dinámicos: X desmoronable · u/n bloques de campana (cada dash alterna) · g/j plataformas fantasma
    · p superficie de campana (portal solo con la campana) · r/t pinchos retráctiles · H rejas · Z barrera arcana
    · { } ballestas · Y resorte
  · entidades: orbes (o/O), plataformas en riel, engranes elevadores, aplastadores, contrapesos (sólidos móviles,
    con superficie de portal opcional), péndulos, sierras, flamas, viento, ballestas y virotes que se clavan en W,
    armaduras (se derriban con dash por la espalda) y la Niebla Maldita.

Los valores de aquí son la especificación que deben respetar los scripts de Unity del Nivel 2.
"""
import math
import sim as S
from sim import DT, G, PW, PH, BASE_GS, JUMP_V, MAX_FALL, sign

S.SOLID.add("H")           # las rejas frenan al gato (el rayo las atraviesa: ver raycast)

BEAT = 1.2
HALF = 0.6
# ---- técnica (PlayerDash.cs) ----
WAVEDASH_X = 25.0
WAVEDASH_JUMP = 0.85
WALL_BOUNCE_X = WAVEDASH_X * 0.45
WALL_BOUNCE_Y = 1.2
WAVEDASH_MIN_AIR = 0.05
# ---- elementos de la torre ----
ORB_R = 0.5
ORB_RESPAWN = 2.5
CRUMBLE_SHAKE = 0.5
CRUMBLE_GONE = 2.5
SPRING_V = 18.0
SPRING_SIDE = (14.0, 7.0)
LIFT_CAP = 14.0           # impulso máximo heredado de una plataforma al saltar
LIFT_GRACE = 0.12         # el impulso se conserva un instante tras frenar el engrane
GEAR_SPEED = 20.0
GEAR_RETURN = 3.0
GEAR_PAUSE = 0.4
GEAR_DELAY = 0.1
CRUSH_FALL = 24.0
CRUSH_RISE = 2.0
CRUSH_WAIT = 0.6
CRUSH_TELL = 0.25
ARMOR_SPEED = 1.5
ARMOR_TURN = 0.4
ARMOR_W, ARMOR_H = 0.9, 1.5
BOLT_SPEED = 14.0
BOLT_STUCK = 2.0
FLAME_W = 0.8
WIND_SPEED = 10.0
FOG_SPEED = 2.5
SAW_R = 0.7
BLADE_R = 0.6
CW_SPEED = 4.0


def phase_on(t, period, duty, offset=0.0):
    return ((t + offset) % period) < duty - 1e-9


def circle_box(cx, cy, r, x0, y0, x1, y1):
    nx = min(max(cx, x0), x1)
    ny = min(max(cy, y0), y1)
    return math.hypot(nx - cx, ny - cy) <= r


def boxes(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


# =============================================================================
# Sólidos móviles
# =============================================================================
class Mover:
    """Bloque sólido móvil (coordenadas de mundo, y hacia arriba). portal: caras con superficie de portal."""
    kind = "mover"

    def __init__(self, x, y, w, h, portal=(), oneway=False):
        self.x, self.y, self.w, self.h = x, y, w, h      # esquina inferior izquierda
        self.vx = self.vy = 0.0
        self.portal = set(portal)                        # {"up","down","left","right"}
        self.oneway = oneway
        self.last_v = (0.0, 0.0)
        self.last_v_t = -99.0

    def box(self):
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    def update(self, sim, t, riding):
        pass

    def set_pos(self, x, y, t):
        self.vx, self.vy = (x - self.x) / DT, (y - self.y) / DT
        if abs(self.vx) > 0.01 or abs(self.vy) > 0.01:
            self.last_v = (self.vx, self.vy)
            self.last_v_t = t
        self.x, self.y = x, y


def path_pos(pts, speed, t, pause=0.3, loop=False):
    """Posición en una ruta de puntos recorrida a velocidad constante (ida y vuelta o en bucle) con pausas."""
    segs = list(zip(pts, pts[1:] + ([pts[0]] if loop else [])))
    if not loop:
        segs = segs + [(b, a) for a, b in reversed(segs)]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    total = sum(L / speed + pause for L in lens)
    u = t % total
    for (a, b), L in zip(segs, lens):
        d = L / speed
        if u < pause:
            return a
        u -= pause
        if u < d:
            k = u / d
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        u -= d
    return pts[0]


class Rail(Mover):
    """Plataforma en riel: recorre una ruta con el reloj global (no se reinicia al morir)."""
    kind = "rail"

    def __init__(self, pts, w, h=1.0, speed=3.0, pause=0.3, loop=False, offset=0.0, portal=()):
        self.pts, self.speed, self.pause, self.loop, self.offset = pts, speed, pause, loop, offset
        x, y = path_pos(pts, speed, offset, pause, loop)
        Mover.__init__(self, x, y, w, h, portal)

    def update(self, sim, t, riding):
        x, y = path_pos(self.pts, self.speed, t + DT + self.offset, self.pause, self.loop)
        self.set_pos(x, y, t)


class Gear(Mover):
    """Engrane elevador (zip mover): quieto en A; al pisarlo sale hacia B a 20 u/s, pausa y vuelve lento."""
    kind = "gear"

    def __init__(self, a, b, w, h=1.0, portal=()):
        Mover.__init__(self, a[0], a[1], w, h, portal)
        self.a, self.b = a, b
        self.state, self.t0 = "idle", 0.0

    def update(self, sim, t, riding):
        ax, ay = self.a
        bx, by = self.b
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        x, y = self.x, self.y
        if self.state == "idle":
            if riding:
                self.state, self.t0 = "arm", t
        elif self.state == "arm":
            if t - self.t0 >= GEAR_DELAY:
                self.state = "go"
        elif self.state == "go":
            d = math.hypot(bx - x, by - y)
            step = GEAR_SPEED * DT
            if d <= step:
                x, y = bx, by
                self.state, self.t0 = "pause", t
            else:
                x, y = x + ux * step, y + uy * step
        elif self.state == "pause":
            if t - self.t0 >= GEAR_PAUSE:
                self.state = "back"
        elif self.state == "back":
            d = math.hypot(ax - x, ay - y)
            step = GEAR_RETURN * DT
            if d <= step:
                x, y = ax, ay
                self.state = "idle"
            else:
                x, y = x - ux * step, y - uy * step
        self.set_pos(x, y, t)


class Crusher(Mover):
    """Aplastador: cae cuando el gato pasa por debajo, espera y sube lento. Su cara de arriba es un elevador."""
    kind = "crusher"

    def __init__(self, x, y, w, h):
        Mover.__init__(self, x, y, w, h)
        self.home = y
        self.state, self.t0 = "idle", 0.0

    def update(self, sim, t, riding):
        x0, y0, x1, y1 = sim.aabb()
        y = self.y
        if self.state == "idle":
            under = x1 > self.x - 0.2 and x0 < self.x + self.w + 0.2 and y1 <= self.y + 0.01 and \
                sim.clear_column(self.x, self.x + self.w, y1, self.y)
            if under:
                self.state, self.t0 = "tell", t
        elif self.state == "tell":
            if t - self.t0 >= CRUSH_TELL:
                self.state = "fall"
        elif self.state == "fall":
            ny = y - CRUSH_FALL * DT
            floor = sim.floor_below(self.x, self.x + self.w, y)
            if ny <= floor:
                ny = floor
                self.state, self.t0 = "wait", t
            y = ny
        elif self.state == "wait":
            if t - self.t0 >= CRUSH_WAIT:
                self.state = "rise"
        elif self.state == "rise":
            y = min(self.home, y + CRUSH_RISE * DT)
            if y >= self.home:
                self.state = "idle"
        self.set_pos(self.x, y, t)


class CounterPair:
    """Contrapeso: dos plataformas unidas por cadena; pisar A la baja (sube B) hasta travel; pisar B regresa a 0."""

    def __init__(self, a, b, travel):
        self.a, self.b, self.travel, self.s = a, b, travel, 0.0
        self.a0, self.b0 = a.y, b.y


class CWPlat(Mover):
    kind = "counter"

    def __init__(self, x, y, w, h=1.0):
        Mover.__init__(self, x, y, w, h)
        self.pair, self.side = None, 0

    def update(self, sim, t, riding):
        p = self.pair
        if self.side == 0:          # la plataforma A decide por las dos
            ra = sim.riding is p.a
            rb = sim.riding is p.b
            if ra and not rb:
                p.s = min(p.travel, p.s + CW_SPEED * DT)
            elif rb and not ra:
                p.s = max(0.0, p.s - CW_SPEED * DT)
            p.a.set_pos(p.a.x, p.a0 - p.s, t)
            p.b.set_pos(p.b.x, p.b0 + p.s, t)


# =============================================================================
# Sala dinámica: los tiles cambian con el estado del simulador
# =============================================================================
class DynRoom(S.Room):
    def __init__(self, rows, exit_side):
        S.Room.__init__(self, rows, exit_side)
        self.sim = None

    def raw(self, cx, cy):
        r = self.h - 1 - cy
        if cx < 0 or cx >= self.w or r < 0 or r >= self.h:
            return "."
        return self.rows[r][cx]

    def cell(self, cx, cy):
        c = self.raw(cx, cy)
        if c in "#WP=^v<>~H.":
            return c
        s = self.sim
        t = s.t
        if c == "X":
            return "#" if s.crumble_solid(cx, cy) else "."
        if c == "u":
            return "#" if s.bell_solid("u") else "."
        if c == "n":
            return "#" if s.bell_solid("n") else "."
        if c == "g":
            return "=" if phase_on(t, 2 * BEAT, BEAT) else "."
        if c == "j":
            return "=" if not phase_on(t, 2 * BEAT, BEAT) else "."
        if c == "p":
            return "P" if phase_on(t, 2 * BEAT, BEAT) else "#"
        if c == "r":
            return "^" if phase_on(t, BEAT, HALF) else "."
        if c == "t":
            return "^" if not phase_on(t, BEAT, HALF) else "."
        if c in "{}D":
            return "#"
        return "."                   # Z barrera, Y resorte y entidades: aire para la física


# =============================================================================
# Simulador
# =============================================================================
class Sim2(S.Sim):
    def __init__(self, room, spawn, ents):
        S.Sim.__init__(self, room, spawn, ents.get("bats", ()), (), ents.get("gems", ()))
        room.sim = self
        self.movers = list(ents.get("movers", ()))
        self.pairs = list(ents.get("pairs", ()))
        self.orbs = [[x, y, k, True, 0.0] for (x, y, k) in ents.get("orbs", ())]
        self.springs = [[x, y, d, -9.0] for (x, y, d) in ents.get("springs", ())]
        self.pendulums = list(ents.get("pendulums", ()))   # dict(px,py,L,amp,period,offset)
        self.saws = list(ents.get("saws", ()))             # dict(pts,speed,pause,offset,r)
        self.flames = list(ents.get("flames", ()))         # dict(x0,y0,x1,y1,period,duty,offset)
        self.winds = list(ents.get("winds", ()))           # dict(x0,y0,x1,y1,dx,dy,speed,period,duty,offset)
        self.crossbows = list(ents.get("crossbows", ()))   # dict(x,y,dir,period,offset)
        self.armors = [dict(a) for a in ents.get("armors", ())]
        for a in self.armors:
            a["x"], a["facing"], a["turn_until"] = a["x0"], a.get("face", 1), -1.0
        self.fog = ents.get("fog")                         # dict(y0,speed,delay)
        self.bolts = []          # virotes en vuelo: [x, y, dir]
        self.stuck = []          # virotes clavados: [x0, y, x1, t_fin]
        # tiles desmoronables agrupados por tramos horizontales
        self.crumble = {}
        self.crumble_groups = []
        for r, row in enumerate(room.rows):
            c = 0
            while c < room.w:
                if row[c] == "X":
                    c0 = c
                    while c < room.w and row[c] == "X":
                        c += 1
                    cy = room.h - 1 - r
                    g = {"cells": [(x, cy) for x in range(c0, c)], "state": "solid", "t0": 0.0}
                    self.crumble_groups.append(g)
                    for cell in g["cells"]:
                        self.crumble[cell] = g
                else:
                    c += 1
        self.bell = 0            # 0: azul (u) sólido · 1: naranja (n) sólido
        self.bell_wait = False   # el bloque que se acaba de activar espera a que el gato salga
        self.portal_attach = {}
        self.riding = None
        self.lift = (0.0, 0.0)
        self.lift_t = -99.0
        self.require_air = False
        self.dash_in_air = False
        self.dash_air = 0.0
        self.max_charges = 1
        self.events = []

    # ------------------------------------------------------------ estado de tiles
    def crumble_solid(self, cx, cy):
        g = self.crumble.get((cx, cy))
        return g is None or g["state"] != "gone"

    def bell_solid(self, ch):
        active = (self.bell == 0) == (ch == "u")
        if active and self.bell_wait:
            return False
        return active

    def raw(self, cx, cy):
        return self.room.raw(cx, cy)

    def clear_column(self, x0, x1, ya, yb):
        """True si entre ya (abajo) y yb (arriba) no hay sólidos estáticos en las columnas x0..x1."""
        for cx in range(int(math.floor(x0)), int(math.ceil(x1))):
            for cy in range(int(math.floor(ya)), int(math.ceil(yb))):
                if self.room.cell(cx, cy) in S.SOLID:
                    return False
        return True

    def floor_below(self, x0, x1, y):
        best = -50.0
        for cx in range(int(math.floor(x0)), int(math.ceil(x1))):
            cy = int(math.floor(y - 1e-6))
            while cy > -5:
                if self.room.cell(cx, cy) in S.SOLID:
                    best = max(best, cy + 1.0)
                    break
                cy -= 1
        return best

    # ------------------------------------------------------------ colisiones con móviles
    def mover_hit(self, box, exclude=None, prev_bottom=None):
        for m in self.solids():
            if m is exclude:
                continue
            mb = m.box()
            if not boxes(box, mb):
                continue
            if m.oneway and (prev_bottom is None or prev_bottom < mb[3] - 1e-6):
                continue
            return m
        return None

    def solids(self):
        out = list(self.movers)
        for st in self.stuck:
            b = Mover(st[0], st[1] - 0.2, st[2] - st[0], 0.2, oneway=True)
            out.append(b)
        return out

    def check_ground(self):
        if S.Sim.check_ground(self):
            return True
        return self.ground_mover() is not None

    def ground_mover(self):
        x0, y0, x1, y1 = self.aabb()
        w = PW * 0.9
        probe = (self.x - w / 2, y0 - S.GROUND_CHECK, self.x + w / 2, y0)
        for m in self.solids():
            mb = m.box()
            if boxes(probe, mb) and y0 >= mb[3] - 0.05:
                return m
        return None

    def move_axis(self, dx, dy, exclude=None):
        if dx == 0 and dy == 0:
            return
        steps = max(1, int(math.ceil(max(abs(dx), abs(dy)) / 0.2)))
        sx, sy = dx / steps, dy / steps
        for _ in range(steps):
            prev_bottom = self.y - PH / 2
            self.x += sx
            self.y += sy
            x0, y0, x1, y1 = self.aabb()
            hit = False
            for cx in range(int(math.floor(x0)), int(math.floor(x1 - 1e-9)) + 1):
                for cy in range(int(math.floor(y0)), int(math.floor(y1 - 1e-9)) + 1):
                    if not self.solid_at(cx, cy, prev_bottom if sy < 0 else None):
                        continue
                    hit = True
                    self.resolve(sx, sy, cx, cy, cx + 1, cy + 1)
                    x0, y0, x1, y1 = self.aabb()
            m = self.mover_hit(self.aabb(), exclude, prev_bottom if sy < 0 else None)
            if m is not None:
                hit = True
                b = m.box()
                self.resolve(sx, sy, b[0], b[1], b[2], b[3])
            if hit:
                if sx != 0:
                    self.vx = 0.0
                else:
                    self.vy = 0.0
                return

    def resolve(self, sx, sy, bx0, by0, bx1, by1):
        if sx > 0:
            self.x = bx0 - PW / 2 - 1e-6
        elif sx < 0:
            self.x = bx1 + PW / 2 + 1e-6
        elif sy > 0:
            self.y = by0 - PH / 2 - 1e-6
        elif sy < 0:
            self.y = by1 + PH / 2 + 1e-6

    def overlaps_solid(self):
        x0, y0, x1, y1 = self.aabb()
        x0, y0, x1, y1 = x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02
        if self.overlaps(x0, y0, x1, y1, S.SOLID):
            return True
        for m in self.movers:
            if not m.oneway and boxes((x0, y0, x1, y1), m.box()):
                return True
        return False

    # ------------------------------------------------------------ raycast con rejas y móviles
    def raycast(self, ox, oy, tx, ty):
        dx, dy = tx - ox, ty - oy
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return None
        dx, dy = dx / L, dy / L
        cx, cy = int(math.floor(ox)), int(math.floor(oy))
        stepx = 1 if dx > 0 else -1
        stepy = 1 if dy > 0 else -1
        tmx = ((cx + (stepx > 0)) - ox) / dx if dx != 0 else 1e9
        tmy = ((cy + (stepy > 0)) - oy) / dy if dy != 0 else 1e9
        tdx = abs(1 / dx) if dx != 0 else 1e9
        tdy = abs(1 / dy) if dy != 0 else 1e9
        tt = 0.0
        grid = None
        while tt < S.GUN_RANGE:
            if tmx < tmy:
                tt = tmx
                tmx += tdx
                cx += stepx
                n = (-stepx, 0)
            else:
                tt = tmy
                tmy += tdy
                cy += stepy
                n = (0, -stepy)
            c = self.room.cell(cx, cy)
            if c == "H":
                continue
            if c in S.SOLID or c in S.HAZARD:
                grid = (cx, cy, n[0], n[1], ox + dx * tt, oy + dy * tt, c)
                break
        best = grid
        bt = tt if grid else 1e9
        for m in self.movers:
            hit = ray_box(ox, oy, dx, dy, m.box())
            if hit and hit[0] < bt:
                bt = hit[0]
                nx, ny = hit[1]
                best = (None, None, nx, ny, ox + dx * bt, oy + dy * bt, ("M", m))
        return best

    def fire(self, color, target):
        hit = self.raycast(self.x, self.y, target[0], target[1])
        if hit is not None and isinstance(hit[6], tuple):
            m = hit[6][1]
            nx, ny = hit[2], hit[3]
            face = {(0, 1): "up", (0, -1): "down", (-1, 0): "left", (1, 0): "right"}[(nx, ny)]
            if face not in m.portal:
                self.trace.append(("fallo-portal-movil", color))
                return False
            x0, y0, x1, y1 = m.box()
            half = S.PORTAL_W / 2
            if ny != 0:
                if x1 - x0 < S.PORTAL_W:
                    return False
                px = min(max(hit[4], x0 + half), x1 - half)
                py = y1 if ny > 0 else y0
            else:
                if y1 - y0 < S.PORTAL_W:
                    return False
                py = min(max(hit[5], y0 + half), y1 - half)
                px = x1 if nx > 0 else x0
            self.portals[color] = (px, py, nx, ny)
            self.portal_attach[color] = m
            self.trace.append(("portal-movil", color, (round(px, 2), round(py, 2), nx, ny)))
            return True
        ok = S.Sim.fire(self, color, target)
        if ok:
            self.portal_attach.pop(color, None)
        return ok

    # ------------------------------------------------------------ paso
    def start_dash(self):
        S.Sim.start_dash(self)
        self.bell = 1 - self.bell
        x0, y0, x1, y1 = self.aabb()
        ch = "u" if self.bell == 0 else "n"
        self.bell_wait = self.over_raw(ch)
        self.dash_in_air = not self.grounded
        self.dash_air = 0.0
        self.events.append(("dash", round(self.t, 2), self.dash_dir))

    def over_raw(self, ch):
        x0, y0, x1, y1 = self.aabb()
        for cx in range(int(math.floor(x0 + 0.02)), int(math.floor(x1 - 0.02)) + 1):
            for cy in range(int(math.floor(y0 + 0.02)), int(math.floor(y1 - 0.02)) + 1):
                if self.raw(cx, cy) == ch:
                    return True
        return False

    def wavedash(self, from_air):
        dirx = sign(self.dash_dir[0]) or self.facing
        self.dashing = False
        self.redirected = False
        self.vx, self.vy = dirx * WAVEDASH_X, JUMP_V * WAVEDASH_JUMP
        self.gs = BASE_GS
        self.after_tech(from_air)
        self.facing = dirx
        self.last_grounded = -999.0
        self.events.append(("wavedash" if from_air else "hyperdash", round(self.t, 2)))

    def wall_tech(self, side, from_air):
        away = -side or -self.facing
        up = self.dash_dir[1] > 0.1
        self.dashing = False
        self.redirected = False
        if up:
            self.vx, self.vy = away * WALL_BOUNCE_X, JUMP_V * WALL_BOUNCE_Y
        else:
            self.vx, self.vy = away * WAVEDASH_X, JUMP_V * WAVEDASH_JUMP
        self.gs = BASE_GS
        self.after_tech(from_air)
        self.facing = away
        self.last_wall = -999.0
        self.last_grounded = -999.0
        self.hlock_until = max(self.hlock_until, self.t + S.WJ_LOCK)
        self.events.append(("wall-bounce" if up else "wall-wavedash", round(self.t, 2)))

    def after_tech(self, from_air):
        if from_air:
            self.charges = max(self.charges, 1)
        else:
            self.charges = 0
            self.require_air = True
        self.jump_rising = True
        self.consume_jump()

    def step(self):
        inp = self.inp
        t = self.t
        # ---- Update(): input ----
        if inp.jump_pressed:
            self.last_jump_pressed = t
        if self.prev_jump_held and not inp.jump_held:
            self.pending_cut = True
        self.prev_jump_held = inp.jump_held
        if self.dashing:
            if abs(self.dash_dir[0]) > 0.01:
                self.facing = 1 if self.dash_dir[0] > 0 else -1
        elif t >= self.hlock_until and abs(inp.mx) > 0.2:
            self.facing = 1 if inp.mx > 0 else -1
        if inp.dash_pressed and not self.dashing and self.charges > 0 and t - self.last_dash_t >= S.DASH_COOLDOWN:
            self.start_dash()
        if inp.fire:
            self.fire(*inp.fire)
        inp.jump_pressed = False
        inp.dash_pressed = False
        inp.fire = None

        # ---- mundo: sólidos móviles (llevan / empujan al gato) ----
        self.update_world(t)
        if self.dead:
            return self.finish()

        # ---- PlayerMovement.FixedUpdate ----
        self.grounded = self.check_ground() and self.vy <= 0.1 + max(0.0, self.riding.vy if self.riding else 0.0)
        self.touch_wall, self.wall_side = self.check_wall()
        if self.grounded:
            self.last_grounded = t
            self.jump_rising = False
        if self.touch_wall and not self.grounded:
            self.last_wall = t
            self.last_wall_side = self.wall_side
        gm = self.ground_mover() if self.grounded else None
        if gm is not None:
            self.lift, self.lift_t = (gm.vx, gm.vy), t
        if self.bell_wait and not self.over_raw("u" if self.bell == 0 else "n"):
            self.bell_wait = False

        if self.dashing:
            if not self.grounded:
                self.dash_air += DT
            buffered = t - self.last_jump_pressed <= S.BUFFER
            done = False
            if buffered:
                touches_ground = self.grounded or t - self.last_grounded <= S.COYOTE
                valid = self.dash_dir[1] < -0.1 or (touches_ground and abs(self.dash_dir[0]) > 0.1)
                from_air = self.dash_in_air and self.dash_air >= WAVEDASH_MIN_AIR
                if touches_ground and valid:
                    self.wavedash(from_air)
                    done = True
                else:
                    side = self.wall_side
                    touches_wall = (self.touch_wall and not self.grounded) or \
                        (t - self.last_wall <= S.WALL_COYOTE and self.last_wall_side != 0)
                    if side == 0:
                        side = self.last_wall_side
                    if touches_wall and side != 0:
                        self.wall_tech(side, from_air)
                        done = True
            if not done:
                self.pending_cut = False      # PlayerMovement descarta el corte de salto durante el dash
                self.wall_sliding = False
                self.gs = 0.0
                self.vx = self.dash_dir[0] * self.dash_speed
                self.vy = self.dash_dir[1] * self.dash_speed
                if t >= self.dash_end_t - 1e-9:
                    self.end_dash()
        if not self.dashing:
            self.player_move(t, inp)

        self.prestep = (self.vx, self.vy)
        # ---- física ----
        self.vy -= G * self.gs * DT
        self.apply_wind(t)
        self.move_axis(self.vx * DT, 0)
        self.move_axis(0, self.vy * DT)

        # ---- triggers ----
        self.check_portals()
        self.check_entities()
        self.check_tower(t)
        if self.hazard_hit():
            self.die("pinchos")
        if self.y < -2:
            self.die("caída al vacío")
        self.check_exit()
        return self.finish()

    def finish(self):
        self.t += DT
        self.trace.append((self.x, self.y))

    def player_move(self, t, inp):
        vx, vy = self.vx, self.vy
        mx = inp.mx if abs(inp.mx) >= 0.2 else 0
        if t - self.last_jump_pressed <= S.BUFFER:
            if t - self.last_grounded <= S.COYOTE:
                vy = JUMP_V
                # impulso heredado de la plataforma (riel, engrane, contrapeso)
                if t - self.lift_t <= LIFT_GRACE:
                    lx, ly = self.lift
                    vx += max(-LIFT_CAP, min(LIFT_CAP, lx))
                    vy += max(0.0, min(LIFT_CAP, ly))
                    if abs(lx) > 0.5 or ly > 0.5:
                        self.events.append(("lift", round(t, 2), (round(lx, 1), round(ly, 1))))
                self.jump_rising = True
                self.consume_jump()
                self.last_grounded = -999.0
            elif t - self.last_wall <= S.WALL_COYOTE and self.last_wall_side != 0:
                away = -self.last_wall_side
                vx = away * S.WJ_X
                vy = S.WJ_Y
                self.facing = away
                self.jump_rising = True
                self.consume_jump()
                self.last_wall = -999.0
                self.hlock_until = max(self.hlock_until, t + S.WJ_LOCK)
        if self.pending_cut:
            if self.jump_rising and vy > 0:
                vy *= S.JUMP_CUT
            self.jump_rising = False
            self.pending_cut = False
        if vy <= 0:
            self.jump_rising = False
        if t >= self.hlock_until:
            target = mx * S.MAX_RUN
            has = mx != 0
            over = abs(vx) > S.MAX_RUN
            same = has and sign(mx) == sign(vx)
            if over and (same or not has):
                acc = S.OVER_GROUND if self.grounded else S.OVER_AIR
                target = sign(vx) * S.MAX_RUN
                if not has and self.grounded:
                    target = 0.0
            elif has:
                acc = S.GROUND_ACC if self.grounded else S.AIR_ACC
                if abs(vx) > 0.01 and sign(target) != sign(vx):
                    acc *= S.TURN_MULT
            else:
                acc = S.GROUND_DEC if self.grounded else S.AIR_DEC
            vx = S.move_towards(vx, target, acc * DT)
        pushing = self.touch_wall and mx != 0 and sign(mx) == self.wall_side
        self.wall_sliding = (not self.grounded) and pushing and vy < 0
        self.gs = BASE_GS * (S.FALL_MULT if vy < 0 else 1.0)
        if self.wall_sliding:
            if vy < -S.WALL_SLIDE_MAX:
                vy = S.move_towards(vy, -S.WALL_SLIDE_MAX, S.WALL_SLIDE_DEC * DT)
        elif vy < -MAX_FALL:
            vy = -MAX_FALL
        self.vx, self.vy = vx, vy
        if self.grounded:
            if self.require_air:
                pass
            elif self.charges < 1 and t - self.last_dash_t > 0.02:
                self.charges = 1
        elif self.require_air:
            self.require_air = False

    # ------------------------------------------------------------ mundo
    def update_world(self, t):
        # ¿sobre qué móvil está parado el gato antes de que se muevan?
        self.riding = self.ground_mover() if (self.vy <= 0.5 and not self.dashing) else None
        if self.riding is not None:
            x0, y0, x1, y1 = self.aabb()
            if y0 < self.riding.box()[3] - 0.06:
                self.riding = None
        old = {id(m): (m.x, m.y) for m in self.movers}
        for m in self.movers:
            m.update(self, t, m is self.riding)
        moved = []
        for m in self.movers:
            ox, oy = old[id(m)]
            dx, dy = m.x - ox, m.y - oy
            if dx == 0 and dy == 0:
                continue
            moved.append((m, dx, dy))
            for color, am in self.portal_attach.items():
                if am is m and color in self.portals:
                    px, py, nx, ny = self.portals[color]
                    self.portals[color] = (px + dx, py + dy, nx, ny)
        # primero lleva al gato la plataforma en la que está parado, luego empujan las demás
        moved.sort(key=lambda e: 0 if e[0] is self.riding else 1)
        for m, dx, dy in moved:
            if m is self.riding:
                self.move_axis(dx, 0, exclude=m)
                vy_keep = self.vy
                self.move_axis(0, dy, exclude=m)
                self.vy = vy_keep
            elif boxes(self.aabb(), m.box()) and not m.oneway:
                b = m.box()
                if abs(dy) >= abs(dx):
                    if dy > 0:
                        self.y = b[3] + PH / 2 + 1e-6
                        self.vy = max(self.vy, m.vy)
                    else:
                        self.y = b[1] - PH / 2 - 1e-6
                        self.vy = min(self.vy, m.vy)
                else:
                    self.x = b[2] + PW / 2 + 1e-6 if dx > 0 else b[0] - PW / 2 - 1e-6
        if moved and self.overlaps_solid():
            kinds = ",".join(sorted(set(m.kind for m, _, _ in moved)))
            self.die("aplastado (%s)" % kinds)
            return
        # contrapesos (las plataformas ya se movieron en update)
        # crumble, orbes, bolas de fuego, etc. se actualizan en check_tower

    def apply_wind(self, t):
        for w in self.winds:
            if not phase_on(t, w.get("period", 1.0), w.get("duty", 1.0), w.get("offset", 0.0)):
                continue
            if not (w["x0"] <= self.x <= w["x1"] and w["y0"] <= self.y <= w["y1"]):
                continue
            sp = w.get("speed", WIND_SPEED)
            if w["dx"]:
                self.move_axis(w["dx"] * sp * DT, 0)
            if w["dy"] > 0:
                self.vy = min(self.vy + 55.0 * DT, max(self.vy, 7.0))
            elif w["dy"] < 0:
                self.move_axis(0, -sp * DT)

    def check_tower(self, t):
        x0, y0, x1, y1 = self.aabb()
        box = (x0, y0, x1, y1)
        # ---- desmoronables: se activan al pararse encima
        if self.grounded or self.check_ground():
            probe = (self.x - PW * 0.45, y0 - 0.1, self.x + PW * 0.45, y0)
            for cx in range(int(math.floor(probe[0])), int(math.floor(probe[2] - 1e-9)) + 1):
                cy = int(math.floor(y0 - 0.05))
                g = self.crumble.get((cx, cy))
                if g is not None and g["state"] == "solid":
                    g["state"], g["t0"] = "shake", t
                    self.events.append(("desmorona", round(t, 2), g["cells"][0]))
        for g in self.crumble_groups:
            if g["state"] == "shake" and t - g["t0"] >= CRUMBLE_SHAKE:
                g["state"], g["t0"] = "gone", t
            elif g["state"] == "gone" and t - g["t0"] >= CRUMBLE_GONE:
                inside = any(boxes(box, (cx, cy, cx + 1, cy + 1)) for cx, cy in g["cells"])
                if not inside:
                    g["state"] = "solid"
        # ---- orbes
        for o in self.orbs:
            if not o[3]:
                if t >= o[4]:
                    o[3] = True
                continue
            if circle_box(o[0], o[1], ORB_R, *box):
                cap = 2 if o[2] == 2 else 1
                if self.charges < cap:
                    self.charges = cap
                    o[3] = False
                    o[4] = t + ORB_RESPAWN
                    self.events.append(("orbe", round(t, 2), cap))
        # ---- resortes
        for sp in self.springs:
            sx, sy, d, last = sp
            if t - last < 0.2:
                continue
            if d == "up":
                hb = (sx + 0.1, sy, sx + 0.9, sy + 0.5)
                if boxes(box, hb) and self.vy <= 0.5:
                    self.spring(sp, 0.0, SPRING_V)
            else:
                k = 1 if d == "right" else -1
                hb = (sx + (0.5 if k < 0 else 0.0), sy + 0.1, sx + (1.0 if k < 0 else 0.5), sy + 0.9)
                if boxes(box, hb):
                    self.spring(sp, k * SPRING_SIDE[0], SPRING_SIDE[1])
        # ---- barrera arcana: borra los portales
        if self.portals:
            for cx in range(int(math.floor(x0)), int(math.floor(x1 - 1e-9)) + 1):
                for cy in range(int(math.floor(y0)), int(math.floor(y1 - 1e-9)) + 1):
                    if self.raw(cx, cy) == "Z":
                        self.portals.clear()
                        self.portal_attach.clear()
                        self.events.append(("barrera", round(t, 2)))
        # ---- superficies de campana apagadas cierran su portal
        for color in list(self.portals):
            if color in self.portal_attach:
                continue
            px, py, nx, ny = self.portals[color]
            c = (int(math.floor(px - nx * 0.05)), int(math.floor(py - ny * 0.05)))
            if self.raw(*c) == "p" and self.room.cell(*c) != "P":
                del self.portals[color]
        # ---- peligros móviles
        for p in self.pendulums:
            bx, by = pendulum_pos(p, t)
            if circle_box(bx, by, p.get("r", BLADE_R), *box):
                self.die("péndulo")
        for s in self.saws:
            bx, by = path_pos(s["pts"], s.get("speed", 4.0), t + s.get("offset", 0.0), s.get("pause", 0.0), s.get("loop", False))
            if circle_box(bx, by, s.get("r", SAW_R), *box):
                self.die("sierra")
        for f in self.flames:
            if phase_on(t, f.get("period", 2 * BEAT), f.get("duty", BEAT), f.get("offset", 0.0)) and \
                    boxes(box, (f["x0"], f["y0"], f["x1"], f["y1"])):
                self.die("flama")
        # ---- ballestas y virotes
        for cb in self.crossbows:
            per, off = cb.get("period", 2 * BEAT), cb.get("offset", 0.0)
            k = math.floor((t + off) / per + 1e-6)
            if cb.get("_k") != k:
                if "_k" in cb or abs((t + off) - k * per) < DT / 2:
                    self.bolts.append([cb["x"] + 0.5 + cb["dir"] * 0.6, cb["y"] + 0.5, cb["dir"]])
                cb["_k"] = k
        nb = []
        for b in self.bolts:
            b[0] += b[2] * BOLT_SPEED * DT
            front = b[0] + b[2] * 0.3
            cx, cy = int(math.floor(front)), int(math.floor(b[1]))
            c = self.room.cell(cx, cy)
            if c in S.SOLID and c != "H":
                if self.raw(cx, cy) in "WD":
                    face = cx if b[2] > 0 else cx + 1
                    x0s, x1s = (face - 0.8, face) if b[2] > 0 else (face, face + 0.8)
                    self.stuck.append([x0s, b[1] + 0.1, x1s, t + BOLT_STUCK])
                    self.events.append(("virote-clavado", round(t, 2), (cx, cy)))
                continue
            if b[0] < -2 or b[0] > self.room.w + 2:
                continue
            if boxes(box, (b[0] - 0.3, b[1] - 0.1, b[0] + 0.3, b[1] + 0.1)):
                self.die("virote")
            nb.append(b)
        self.bolts = nb
        self.stuck = [s for s in self.stuck if s[3] > t]
        # ---- armaduras
        for a in self.armors:
            if not a.get("alive", True):
                continue
            self.update_armor(a, t)
            ab = (a["x"] - ARMOR_W / 2, a["y"], a["x"] + ARMOR_W / 2, a["y"] + ARMOR_H)
            if boxes(box, ab):
                behind = (self.x - a["x"]) * a["facing"] < 0
                if self.dashing and behind:
                    a["alive"] = False
                    self.charges = max(self.charges, 1)
                    self.events.append(("armadura", round(t, 2)))
                else:
                    self.die("armadura")
        # ---- niebla
        if self.fog:
            fy = self.fog["y0"] + self.fog.get("speed", FOG_SPEED) * max(0.0, t - self.fog.get("delay", 0.0))
            if y0 < fy:
                self.die("niebla")

    def spring(self, sp, vx, vy):
        sp[3] = self.t
        if self.dashing:
            self.dashing = False
        if vx:
            self.vx = vx
            self.hlock_until = max(self.hlock_until, self.t + 0.2)
            self.facing = sign(vx)
        self.vy = vy
        self.gs = BASE_GS
        self.jump_rising = False
        self.pending_cut = False
        self.charges = max(self.charges, 1)
        self.events.append(("resorte", round(self.t, 2)))

    def update_armor(self, a, t):
        if "x" not in a:
            a["x"], a["facing"], a["turn_until"] = a["x0"], a.get("face", 1), -1.0
        if a["xmax"] - a["xmin"] < 0.01:
            return                      # armadura de guardia: no se mueve
        if t < a["turn_until"]:
            return
        if a.get("turning"):
            a["turning"] = False
            a["facing"] = -a["facing"]
        nx = a["x"] + a["facing"] * a.get("speed", ARMOR_SPEED) * DT
        lo, hi = a["xmin"], a["xmax"]
        if nx <= lo or nx >= hi:
            nx = min(max(nx, lo), hi)
            a["turning"] = True
            a["turn_until"] = t + ARMOR_TURN
        a["x"] = nx

    def check_portals(self):
        before = self.teleports
        S.Sim.check_portals(self)
        if self.teleports > before:
            # salida en una superficie móvil: suma la velocidad de la plataforma en la dirección de salida
            for color, (px, py, nx, ny) in self.portals.items():
                m = self.portal_attach.get(color)
                if m is None:
                    continue
                if math.hypot(self.x - px, self.y - py) < 1.5:
                    push = m.vx * nx + m.vy * ny
                    if push > 0:
                        self.vx += nx * push
                        self.vy += ny * push


def pendulum_pos(p, t):
    ang = math.radians(p.get("amp", 60.0)) * math.sin(2 * math.pi * (t + p.get("offset", 0.0)) / p.get("period", 2 * BEAT))
    return (p["px"] + math.sin(ang) * p["L"], p["py"] - math.cos(ang) * p["L"])


def ray_box(ox, oy, dx, dy, b):
    tmin, tmax = -1e9, 1e9
    nmin = None
    for o, d, lo, hi, axis in ((ox, dx, b[0], b[2], 0), (oy, dy, b[1], b[3], 1)):
        if abs(d) < 1e-9:
            if o < lo or o > hi:
                return None
            continue
        t1, t2 = (lo - o) / d, (hi - o) / d
        n1 = (-1, 0) if axis == 0 else (0, -1)
        n2 = (1, 0) if axis == 0 else (0, 1)
        if t1 > t2:
            t1, t2, n1, n2 = t2, t1, n2, n1
        if t1 > tmin:
            tmin, nmin = t1, n1
        tmax = min(tmax, t2)
    if tmax < tmin or tmax < 0 or tmin < 0:
        return None
    return (tmin, nmin)

# -*- coding: utf-8 -*-
"""
Modelos de los peligros dinámicos del Nivel 1 (réplica de los scripts de Unity) y verificación contra las
soluciones (TAS) del simulador: cada sala con objetos debe seguir siendo superable CON sus peligros activos.

Convenciones: coordenadas del simulador (x a la derecha, y hacia ARRIBA desde el piso de la sala).
Los relojes de sala (mareas, géiseres, arañas...) arrancan en t = 0 (el jugador reaparece/entra a la sala).
Los modelos son de lazo abierto: reaccionan a la trayectoria del TAS (la misma que repetiría un jugador exacto).
"""
import math
import sim as S
import tas as T
import salas  # noqa: F401
from plano import ROOMS
from objetos import OBJETOS
import marea

DT = S.DT


# ------------------------------------------------------------------ utilidades
def aabb_gap(a, b):
    """Separación (>0) o penetración (<0, negativa de la menor) entre dos AABB (x0,y0,x1,y1)."""
    dx = max(b[0] - a[2], a[0] - b[2])
    dy = max(b[1] - a[3], a[1] - b[3])
    if dx > 0 or dy > 0:
        return math.hypot(max(dx, 0), max(dy, 0))
    return max(dx, dy)


def circle_gap(box, cx, cy, r):
    nx = min(max(cx, box[0]), box[2])
    ny = min(max(cy, box[1]), box[3])
    return math.hypot(nx - cx, ny - cy) - r


def solid_point(room, x, y, kinds="#WP"):
    return room.cell(int(math.floor(x)), int(math.floor(y))) in kinds


class Model:
    kind = "?"

    def __init__(self, o, room):
        self.o = o
        self.room = room
        self.H = room.h
        self.dead = False
        self.min_gap = 99.0

    def update(self, t, sim):
        pass

    def shape_gap(self, box):
        return 99.0

    def lethal(self):
        return True

    def hit(self, sim):
        """Devuelve 'die', 'kill' o None y acumula la mínima separación."""
        if self.dead:
            return None
        box = sim.aabb()
        box = (box[0] + 0.06, box[1] + 0.06, box[2] - 0.06, box[3] - 0.06)
        g = self.shape_gap(box)
        self.min_gap = min(self.min_gap, g)
        if g < 0:
            return self.on_touch(sim)
        return None

    def on_touch(self, sim):
        return "die"


# ------------------------------------------------------------------ marea de ácido
class Tide(Model):
    kind = "AcidTide"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.x0 = o["x"]
        self.w = o.get("w") or room.w - o["x"]
        self.p = marea.params(o, room.h)
        self.low, self.high, self.floor = self.p["low"], self.p["high"], self.p["floor"]
        self.cur = self.low

    def surface(self, t):
        return marea.surface(self.p, t)

    def update(self, t, sim):
        self.cur = self.surface(t)

    def shape_gap(self, box):
        if self.cur <= self.low + 0.01:
            return 99.0
        top = self.cur - 0.15 - 0.06
        return aabb_gap(box, (self.x0 + 0.06, self.floor, self.x0 + self.w - 0.06, top))


# ------------------------------------------------------------------ géiser
class Geyser(Model):
    kind = "Geyser"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.x = o["x"] + 0.5
        self.y0 = room.h - (o["y"] + 1)
        self.colh = o.get("n") or 4.0
        self.idle = o.get("idle") or 2.0
        self.warn = o.get("warn") or 0.5
        self.hold = o.get("hold") or 1.1
        self.offset = o.get("offset") or 0.0
        self.h = 0.0

    def update(self, t, sim):
        cyc = self.idle + self.warn + self.hold
        u = (t + self.offset) % cyc
        if u < self.idle + self.warn:
            self.h = 0.0
        else:
            u -= self.idle + self.warn
            self.h = self.colh * min(min(1.0, u / 0.12), min(1.0, (self.hold - u) / 0.12))

    def shape_gap(self, box):
        if self.h <= 0.05:
            return 99.0
        return aabb_gap(box, (self.x - 0.34 + 0.03, self.y0, self.x + 0.34 - 0.03, self.y0 + max(0.05, self.h - 0.15)))


# ------------------------------------------------------------------ estalactita
class Stalactite(Model):
    kind = "Stalactite"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.x = o["x"] + 0.5
        self.top = room.h - o["y"]
        self.len = o.get("n") or 2.0
        self.half = o.get("range") or 1.1
        self.shake = o.get("warn") or 0.4
        self.state = "hang"
        self.t0 = 0.0
        self.v = 0.0

    def tip(self):
        return self.top - self.len

    def below_clear(self, px, py):
        y = self.tip() - 0.05
        while y > py:
            if solid_point(self.room, self.x, y, "#WP="):
                return False
            y -= 0.1
        return True

    def update(self, t, sim):
        if self.state == "hang":
            below = self.tip() - sim.y
            if abs(sim.x - self.x) <= self.half and -0.2 <= below <= 12 and self.below_clear(sim.x, sim.y):
                self.state, self.t0 = "shake", t
        elif self.state == "shake":
            if t - self.t0 >= self.shake:
                self.state, self.v = "fall", 0.0
        elif self.state == "fall":
            self.v = min(22.0, self.v + 38.0 * DT)
            dy = self.v * DT
            tip = self.tip()
            y = tip
            hit = False
            while y > tip - dy - 0.05:
                if solid_point(self.room, self.x, y, "#WP="):
                    hit = True
                    break
                y -= 0.05
            if hit:
                self.state = "gone"
            else:
                self.top -= dy

    def shape_gap(self, box):
        if self.state == "gone":
            return 99.0
        h = self.len * (0.55 if self.state in ("hang", "shake") else 0.9)
        return aabb_gap(box, (self.x - 0.28 + 0.04, self.tip() + 0.04, self.x + 0.28 - 0.04, self.tip() + h))


# ------------------------------------------------------------------ araña
class Spider(Model):
    kind = "Spider"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.x = o["x"] + 0.5
        self.anchor = room.h - o["y"]
        self.mode = o.get("mode", "ambush")
        self.maxl = o.get("n") or 5.0
        self.rest = 0.6
        self.drop = o.get("speed") or 16.0
        self.climb = o.get("climb") or 2.4
        self.pause = o.get("hold") or 0.5
        self.tele = o.get("warn") or 0.3
        self.half = o.get("range") or 1.3
        self.idle = o.get("idle") or 1.4
        self.offset = o.get("offset") or 0.0
        self.cool = 0.6
        self.length = self.rest
        self.phase = "idle"
        self.pt = 0.0
        self.cool_until = 0.0

    def cycle(self):
        trv = self.maxl - self.rest
        return self.idle + self.tele + trv / self.drop + self.pause + trv / self.climb

    def update(self, t, sim):
        if self.dead:
            return
        if self.mode == "yoyo":
            u = (t + self.offset) % self.cycle()
            trv = self.maxl - self.rest
            dropt = trv / self.drop
            if u < self.idle:
                self.length = self.rest
            elif (u := u - self.idle) < self.tele:
                self.length = self.rest
            elif (u := u - self.tele) < dropt:
                self.length = self.rest + u * self.drop
            elif (u := u - dropt) < self.pause:
                self.length = self.maxl
            else:
                u -= self.pause
                self.length = max(self.rest, self.maxl - u * self.climb)
            return
        self.pt += DT
        if self.phase == "idle":
            self.length = self.rest
            below = self.anchor - sim.y
            if t >= self.cool_until and abs(sim.x - self.x) <= self.half and 0.3 <= below <= self.maxl + 1.2:
                self.phase, self.pt = "tele", 0.0
        elif self.phase == "tele":
            if self.pt >= self.tele:
                self.phase, self.pt = "drop", 0.0
        elif self.phase == "drop":
            self.length = min(self.maxl, self.length + self.drop * DT)
            if self.length >= self.maxl - 1e-3:
                self.phase, self.pt = "pause", 0.0
        elif self.phase == "pause":
            if self.pt >= self.pause:
                self.phase, self.pt = "climb", 0.0
        elif self.phase == "climb":
            self.length = max(self.rest, self.length - self.climb * DT)
            if self.length <= self.rest + 1e-3:
                self.phase, self.pt = "idle", 0.0
                self.cool_until = t + self.cool

    def shape_gap(self, box):
        return circle_gap(box, self.x, self.anchor - self.length - 0.5, 0.38)

    def on_touch(self, sim):
        return "kill" if sim.dashing else "die"


# ------------------------------------------------------------------ murciélago
class Bat(Model):
    kind = "Bat"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.hx = o["x"] + 0.5
        self.hy = room.h - (o["y"] + 0.5)
        self.pat = o.get("pattern", "hover")
        self.x, self.y = self.hx, self.hy
        self.r = 0.45
        # patrol
        self.route = [(self.hx, self.hy)]
        if o.get("path"):
            p = o["path"]
            for i in range(0, len(p) - 1, 2):
                self.route.append((p[i] + 0.5, room.h - (p[i + 1] + 0.5)))
        else:
            self.route.append((self.hx + (o.get("dx") or 4.0 if self.pat == "patrol" else 0), self.hy - (o.get("dy") or 0.0)))
        self.pspeed = o.get("speed") or 2.5
        self.ppause = o.get("interval") or 0.2
        self.ri, self.rs, self.rp = 0, 1, 0.0
        # circle
        self.cr = o.get("radius") or 2.0
        self.cs = o.get("speed") or 1.4
        self.ca = math.radians(o.get("angle") or 0.0)
        if self.pat == "circle":
            self.x, self.y = self.hx + math.cos(self.ca) * self.cr, self.hy + math.sin(self.ca) * self.cr
        # swoop
        self.range = o.get("range") or 6.5
        self.axis = {"down": (0, -1), "up": (0, 1), "left": (-1, 0), "right": (1, 0)}.get(o.get("dir", "down"), (0, -1))
        self.cone = o.get("angle") or 50.0
        self.tele = o.get("warn") or 0.35
        self.dive = o.get("speed") or 14.0
        self.cool = o.get("interval") or 1.2
        self.sp, self.st = "perch", 0.0
        self.next_clock = 0.0
        self.dend = None

    def in_cone(self, sim):
        dx, dy = sim.x - self.hx, sim.y - self.hy
        d = math.hypot(dx, dy)
        if d > self.range or d < 0.5:
            return False
        ang = math.degrees(math.acos(max(-1, min(1, (dx * self.axis[0] + dy * self.axis[1]) / d))))
        if ang > self.cone:
            return False
        n = int(d / 0.1)
        for i in range(1, n):
            if solid_point(self.room, self.hx + dx * i / n, self.hy + dy * i / n, "#WP="):
                return False
        return True

    def update(self, t, sim):
        if self.dead:
            return
        if self.pat == "patrol":
            if self.rp > 0:
                self.rp -= DT
                return
            tgt = max(0, min(len(self.route) - 1, self.ri + self.rs))
            tx, ty = self.route[tgt]
            d = math.hypot(tx - self.x, ty - self.y)
            st = self.pspeed * DT
            if d <= st:
                self.x, self.y = tx, ty
            else:
                self.x += (tx - self.x) / d * st
                self.y += (ty - self.y) / d * st
            if math.hypot(tx - self.x, ty - self.y) < 0.02:
                self.ri = tgt
                if self.ri == len(self.route) - 1:
                    self.rs = -1
                elif self.ri == 0:
                    self.rs = 1
                self.rp = self.ppause
        elif self.pat == "circle":
            a = self.ca + self.cs * t
            self.x, self.y = self.hx + math.cos(a) * self.cr, self.hy + math.sin(a) * self.cr
        elif self.pat == "swoop":
            self.st += DT
            if self.sp == "perch":
                self.x, self.y = self.hx, self.hy
                if t >= self.next_clock and self.in_cone(sim):
                    self.sp, self.st = "tele", 0.0
            elif self.sp == "tele":
                if self.st >= self.tele:
                    tx, ty = sim.x, sim.y
                    dx, dy = tx - self.x, ty - self.y
                    d = math.hypot(dx, dy) or 1.0
                    self.dend = (tx + dx / d * 1.0, ty + dy / d * 1.0)
                    self.sp, self.st = "dive", 0.0
            elif self.sp == "dive":
                dx, dy = self.dend[0] - self.x, self.dend[1] - self.y
                d = math.hypot(dx, dy)
                step = self.dive * DT
                if d <= step or solid_point(self.room, self.x + dx / (d or 1) * 0.5, self.y + dy / (d or 1) * 0.5, "#WP="):
                    self.sp, self.st = "pause", 0.0
                else:
                    self.x += dx / d * step
                    self.y += dy / d * step
            elif self.sp == "pause":
                if self.st >= 0.3:
                    self.sp, self.st = "return", 0.0
            elif self.sp == "return":
                dx, dy = self.hx - self.x, self.hy - self.y
                d = math.hypot(dx, dy)
                step = 4.0 * DT
                if d <= step:
                    self.x, self.y = self.hx, self.hy
                    self.sp, self.st = "perch", 0.0
                    self.next_clock = t + self.cool
                else:
                    self.x += dx / d * step
                    self.y += dy / d * step

    def shape_gap(self, box):
        return circle_gap(box, self.x, self.y, self.r)

    def on_touch(self, sim):
        if sim.dashing:
            return "kill"
        return "die"


# ------------------------------------------------------------------ gusano
class Worm(Model):
    kind = "Worm"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.x = o["x"] + 0.5
        self.y0 = room.h - (o["y"] + 1)
        self.half = o.get("range") or 2.2
        self.rumble = o.get("warn") or 0.45
        self.bite = o.get("hold") or 1.0
        self.cool = o.get("interval") or 1.5
        self.emerge, self.retract = 0.18, 0.2
        self.state, self.t0 = "hidden", 0.0

    def update(self, t, sim):
        dt = t - self.t0
        if self.state == "hidden":
            if abs(sim.x - self.x) <= self.half and self.y0 - 0.5 <= sim.y <= self.y0 + 3.5:
                self.state, self.t0 = "rumble", t
        elif self.state == "rumble" and dt >= self.rumble:
            self.state, self.t0 = "emerge", t
        elif self.state == "emerge" and dt >= self.emerge:
            self.state, self.t0 = "bite", t
        elif self.state == "bite" and dt >= self.bite:
            self.state, self.t0 = "retract", t
        elif self.state == "retract" and dt >= self.retract:
            self.state, self.t0 = "rest", t
        elif self.state == "rest" and dt >= self.cool:
            self.state, self.t0 = "hidden", t
        self.dt = dt

    def shape_gap(self, box):
        dt = getattr(self, "dt", 0.0)
        armed = self.state == "bite" or (self.state == "emerge" and dt >= self.emerge * 0.5) or \
            (self.state == "retract" and dt < self.retract * 0.4)
        if not armed:
            return 99.0
        return aabb_gap(box, (self.x - 0.7 + 0.05, self.y0, self.x + 0.7 - 0.05, self.y0 + 1.8))


# ------------------------------------------------------------------ roca rodante
class Boulder(Model):
    kind = "Boulder"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.x = o["x"]
        self.y = room.h - o["y"]
        self.dir = -1 if o.get("dir") == "left" else 1
        self.speed = o.get("speed") or 6.5
        self.rumble = o.get("warn") or 0.7
        tr = o.get("trigger")
        if tr:
            self.zone = (tr[0], room.h - tr[3], tr[2], room.h - tr[1])
        else:
            self.zone = (0, 0, room.w, room.h)
        self.state, self.t0 = "wait", 0.0
        self.vx = self.vy = 0.0
        self.r = 1.0

    def ground_y(self, x):
        best = None
        for k in (-1, 0, 1):
            dx = k * 0.5
            y = self.y + 0.3
            while y > self.y - self.r - 1.3:
                if solid_point(self.room, x + dx, y, "#WP="):
                    tgt = (math.floor(y) + 1) + math.sqrt(max(0.0, 1 - dx * dx))
                    if best is None or tgt > best:
                        best = tgt
                    break
                y -= 0.05
        return best

    def update(self, t, sim):
        if self.state == "wait":
            if self.zone[0] <= sim.x <= self.zone[2] and self.zone[1] <= sim.y <= self.zone[3]:
                self.state, self.t0 = "rumble", t
        elif self.state == "rumble":
            if t - self.t0 >= self.rumble:
                self.state = "roll"
        elif self.state == "roll":
            self.vx = min(self.speed, self.vx + 12.0 * DT) if self.dir > 0 else max(-self.speed, self.vx - 12.0 * DT)
            self.x += self.vx * DT
            self.vy -= 30.0 * DT
            ny = self.y + self.vy * DT
            g = self.ground_y(self.x)
            if g is not None and ny <= g:
                ny, self.vy = g, 0.0
            self.y = ny
            # ácido / pinchos bajo la roca
            if self.room.cell(int(math.floor(self.x)), int(math.floor(self.y))) in "~^v<>" or self.y < -3:
                self.state = "gone"

    def shape_gap(self, box):
        if self.state != "roll":
            return 99.0
        return circle_gap(box, self.x, self.y, 0.85)


# ------------------------------------------------------------------ baba móvil
class Slime(Model):
    kind = "Slime"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        self.x = o["x"] + 0.5
        self.y = room.h - (o["y"] + 1)
        self.hx = self.x
        self.pat = o.get("pattern", "idle")
        self.dir = -1 if o.get("dir") == "left" else 1
        self.leash = o.get("range") or 0.0
        self.pspeed = o.get("speed") or 1.2
        self.pause = 0.0
        self.hint = o.get("interval") or 1.8
        self.htele = o.get("warn") or 0.3
        self.hop, self.ht = "rest", 0.0
        self.vx = self.vy = 0.0
        self.sint = o.get("interval") or 2.6
        self.stele = o.get("warn") or 0.45
        self.srange = o.get("range") or 11.0
        self.next_spit = self.sint + (o.get("offset") or 0.0)
        self.tl = -1.0
        self.shots = []   # [x,y,vx,vy]
        self.t = 0.0

    def update(self, t, sim):
        self.t = t
        # proyectiles
        for p in list(self.shots):
            p[3] -= 16.0 * DT
            p[0] += p[2] * DT
            p[1] += p[3] * DT
            if solid_point(self.room, p[0], p[1], "#WP=~"):
                self.shots.remove(p)
        if self.dead:
            return
        if self.pat == "patrol":
            if self.pause > 0:
                self.pause -= DT
                return
            wall = solid_point(self.room, self.x + self.dir * 0.48, self.y + 0.3, "#WP=")
            floor = solid_point(self.room, self.x + self.dir * 0.45, self.y - 0.1, "#WP=")
            beyond = self.leash > 0 and abs(self.x - self.hx) >= self.leash and (self.x - self.hx) * self.dir > 0
            if wall or not floor or beyond:
                self.dir = -self.dir
                self.pause = 0.25
                return
            self.x += self.dir * self.pspeed * DT
        elif self.pat == "hopper":
            if self.hop == "rest":
                self.ht += DT
                if self.ht >= self.hint and abs(sim.x - self.x) <= 8 and abs(sim.y - self.y) <= 4.8:
                    self.hop, self.ht = "crouch", 0.0
            elif self.hop == "crouch":
                self.ht += DT
                if self.ht >= self.htele:
                    side = 1 if sim.x >= self.x else -1
                    if self.leash > 0 and abs(self.x - self.hx) >= self.leash and (self.x - self.hx) * side > 0:
                        side = -side
                    self.dir = side
                    self.vx, self.vy = side * 4.5, 8.0
                    self.hop, self.ht = "air", 0.0
            elif self.hop == "air":
                self.vy -= 28.0 * DT
                nx, ny = self.x + self.vx * DT, self.y + self.vy * DT
                if solid_point(self.room, self.x + (0.5 if self.vx > 0 else -0.5), self.y + 0.3, "#WP="):
                    self.vx, nx = 0.0, self.x
                if self.vy <= 0:
                    for k in range(1, 40):
                        yy = self.y + 0.4 - k * 0.05
                        if yy <= ny:
                            break
                        if solid_point(self.room, nx, yy - 0.02, "#WP="):
                            ny = math.floor(yy) + 0.0 + (1 if False else 0)
                            ny = math.ceil(yy - 0.02)
                            self.hop, self.ht = "rest", 0.0
                            break
                self.x, self.y = nx, ny
        elif self.pat == "spitter":
            if self.tl < 0:
                near = math.hypot(sim.x - self.x, sim.y - (self.y + 0.55)) <= self.srange
                if t >= self.next_spit - self.stele and near:
                    self.tl = self.stele
                elif t >= self.next_spit:
                    self.next_spit += self.sint
            else:
                self.tl -= DT
                if self.tl <= 0:
                    self.tl = -1.0
                    self.next_spit = max(self.next_spit, t) + self.sint
                    fx, fy = self.x, self.y + 0.55
                    dx, dy = sim.x - fx, sim.y - fy
                    fl = min(1.5, max(0.45, abs(dx) / 7.0))
                    self.shots.append([fx, fy, dx / fl, (dy + 0.5 * 16.0 * fl * fl) / fl])

    def shape_gap(self, box):
        g = 99.0
        if not self.dead:
            g = aabb_gap(box, (self.x - 0.4, self.y, self.x + 0.4, self.y + 0.6))
        for p in self.shots:
            g = min(g, circle_gap(box, p[0], p[1], 0.2))
        return g

    def hit(self, sim):
        if self.dead:
            return None
        box = sim.aabb()
        box = (box[0] + 0.06, box[1] + 0.06, box[2] - 0.06, box[3] - 0.06)
        for p in self.shots:
            if circle_gap(box, p[0], p[1], 0.2) < 0:
                return "die"
        body = aabb_gap(box, (self.x - 0.4, self.y, self.x + 0.4, self.y + 0.6))
        self.min_gap = min(self.min_gap, body)
        if body < 0:
            if sim.dashing:
                return "kill"
            if sim.vy <= 0.5 and box[1] >= self.y + 0.6 - 0.3:
                return "bounce"
            return "die"
        return None


# ------------------------------------------------------------------ escarabajo (réplica del reptador)
class Beetle(Model):
    kind = "Beetle"

    def __init__(self, o, room):
        Model.__init__(self, o, room)
        surf = o.get("surface", "floor")
        n = {"floor": (0, 1), "ceiling": (0, -1), "left": (1, 0), "right": (-1, 0)}[surf]
        mv = {"floor": (1, 0), "ceiling": (1, 0), "left": (0, 1), "right": (0, 1)}[surf]
        d = o.get("dir")
        if d:
            mv = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}[d]
        self.n = n
        self.d = mv
        cx, cy = o["x"] + 0.5, room.h - (o["y"] + 0.5)
        self.x, self.y = cx - n[0] * 0.1, cy - n[1] * 0.1
        self.speed = o.get("speed") or 1.8
        self.leash = o.get("range") or 0.0
        self.trav = 0.0

    def solid(self, x, y):
        return solid_point(self.room, x, y, "#WP")

    def ray(self, ox, oy, dx, dy, length):
        k = 0.0
        while k <= length:
            if self.solid(ox + dx * k, oy + dy * k):
                return k
            k += 0.02
        return None

    def update(self, t, sim):
        if self.dead:
            return
        r, step = 0.4, self.speed * DT
        n, d = self.n, self.d
        ahead = self.ray(self.x, self.y, d[0], d[1], r + step + 0.02)
        if ahead is not None:
            px, py = self.x + d[0] * ahead, self.y + d[1] * ahead
            self.x, self.y = px - d[0] * r, py - d[1] * r
            self.n, self.d = (-d[0], -d[1]), n
        else:
            nx, ny = self.x + d[0] * step, self.y + d[1] * step
            under = self.ray(nx + n[0] * 0.1, ny + n[1] * 0.1, -n[0], -n[1], r + 0.3)
            if under is not None:
                hx, hy = nx + n[0] * 0.1 - n[0] * under, ny + n[1] * 0.1 - n[1] * under
                self.x, self.y = hx + n[0] * r, hy + n[1] * r
            else:
                self.x, self.y = nx + d[0] * r - n[0] * r, ny + d[1] * r - n[1] * r
                self.n, self.d = d, (-n[0], -n[1])
            self.trav += step
        if self.leash > 0 and self.trav >= self.leash:
            self.d = (-self.d[0], -self.d[1])
            self.trav = 0.0

    def shape_gap(self, box):
        return circle_gap(box, self.x, self.y, 0.36)

    def on_touch(self, sim):
        return "kill" if sim.dashing else "die"


MODELS = {"AcidTide": Tide, "Geyser": Geyser, "Stalactite": Stalactite, "Spider": Spider, "Bat": Bat,
          "Worm": Worm, "Boulder": Boulder, "Slime": Slime, "Beetle": Beetle}


# ------------------------------------------------------------------ cristales y losas frágiles (modifican la sala)
def set_cell(room, c, r_ascii, ch):
    row = room.rows[r_ascii]
    room.rows[r_ascii] = row[:c] + ch + row[c + 1:]


class Crystals:
    """Bloques de cristal: sólidos hasta que un dash dirigido hacia ellos los rompe (recarga el dash)."""

    def __init__(self, cells, room):
        self.cells = list(cells)
        self.room = room
        self.broken = []
        self.min_gap = 99.0
        for c, r in self.cells:
            set_cell(room, c, r, "#")

    def update(self, t, sim):
        if not sim.dashing:
            return
        box = sim.aabb()
        d = sim.dash_dir
        n = math.hypot(*d) or 1.0
        for c, r in list(self.cells):
            cy = self.room.h - r - 0.5
            cx = c + 0.5
            ex = (c - 0.35, cy - 0.5 - 0.35, c + 1.35, cy + 0.5 + 0.35)
            if aabb_gap(box, ex) >= 0:
                continue
            tx, ty = cx - sim.x, cy - sim.y
            m = math.hypot(tx, ty)
            if m < 1e-4 or (d[0] * tx + d[1] * ty) / (n * m) < 0.35:
                continue
            set_cell(self.room, c, r, ".")
            self.cells.remove((c, r))
            self.broken.append((c, r, round(t, 2)))
            sim.charges = 1

    def hit(self, sim):
        return None


class Crumble:
    """Losas frágiles: tras pisarlas se rompen en 0.35 s (las enlazadas caen juntas) y vuelven a los 2 s."""

    def __init__(self, cells, room, crack=0.35, respawn=2.0):
        self.cells = list(cells)
        self.room = room
        self.crack, self.respawn = crack, respawn
        self.state, self.t0 = "ok", 0.0
        self.max_dwell = 0.0
        self.dwell = 0.0
        self.orig = {(c, r): room.rows[r][c] for c, r in cells}
        self.min_gap = 99.0

    def on_top(self, sim):
        box = sim.aabb()
        feet = box[1]
        for c, r in self.cells:
            top = self.room.h - r
            if abs(feet - top) < 0.12 and box[2] > c + 0.02 and box[0] < c + 0.98:
                return True
        return False

    def update(self, t, sim):
        if self.state == "ok":
            if sim.grounded and self.on_top(sim):
                self.state, self.t0 = "crack", t
        elif self.state == "crack":
            if t - self.t0 >= self.crack:
                self.max_dwell = max(self.max_dwell, 0.0)
                for c, r in self.cells:
                    set_cell(self.room, c, r, ".")
                self.state, self.t0 = "gone", t
        elif self.state == "gone":
            if t - self.t0 >= self.respawn - 0.3:
                for c, r in self.cells:
                    set_cell(self.room, c, r, self.orig[(c, r)])
                self.state = "ok"

    def hit(self, sim):
        return None


# ------------------------------------------------------------------ ejecución
def build(room_def, sim):
    objs, extras = [], []
    cr_cells, br_cells, cr_par = [], [], []
    for o in OBJETOS.get(room_def.id, []):
        t = o["type"]
        if t in MODELS:
            objs.append(MODELS[t](o, sim.room))
        elif t == "BreakableCrystal":
            br_cells.append((int(o["x"]), int(o["y"])))
        elif t == "Crumbling":
            cr_cells.append([(int(o["x"]) + i, int(o["y"])) for i in range(int(o.get("n") or 1))])
            cr_par.append((o.get("warn") or 0.35, o.get("hold") or 2.0))
    if br_cells:
        objs.append(Crystals(br_cells, sim.room))
    for grp, (cw, ch) in zip(cr_cells, cr_par):
        objs.append(Crumble(grp, sim.room, cw, ch))
    return objs


def run_room(room_def, max_t=60.0, stretch=1.0):
    s = room_def.make_sim()
    objs = build(room_def, s)
    info = {"deaths": [], "events": []}
    orig = S.Sim.step

    def step(self):
        t = round(self.t, 4)
        for o in objs:
            o.update(t, self)
        for o in objs:
            res = o.hit(self)
            if res == "die":
                self.die("%s (%s)" % (getattr(o, "kind", "?"), "peligro"))
                info["deaths"].append((t, o.kind))
            elif res == "kill":
                o.dead = True
                self.charges = 1
                info["events"].append((t, o.kind + " derrotado"))
            elif res == "bounce":
                o.dead = True
                self.vy = S.SLIME_BOUNCE
                self.charges = 1
                info["events"].append((t, "rebote en baba"))
        orig(self)

    S.Sim.step = step
    try:
        T.run(s, room_def.solution, max_t)
    except Exception as e:  # noqa
        info["error"] = str(e)
    finally:
        S.Sim.step = orig
    return s, objs, info


def main(only):
    ok_all = True
    for r in ROOMS:
        if only and r.id not in only:
            continue
        if r.id not in OBJETOS:
            continue
        s, objs, info = run_room(r)
        ok = s.exited and not s.dead
        ok_all &= ok
        gaps = []
        for o in objs:
            if hasattr(o, "min_gap") and o.min_gap < 90:
                gaps.append("%s=%.2f" % (getattr(o, "kind", "cristal/losa"), o.min_gap))
            if isinstance(o, Crystals):
                gaps.append("cristales rotos=%d/%d" % (len(o.broken), len(o.broken) + len(o.cells)))
        print("%s %s t=%5.2fs  %s%s%s" % ("OK " if ok else "FALLA", r.id, s.t, s.death_reason,
                                          ("  separaciones mínimas: " + ", ".join(gaps)) if gaps else "",
                                          ("  | " + info.get("error", "")) if info.get("error") else ""))
    print("PELIGROS OK" if ok_all else "HAY FALLAS")
    return ok_all


if __name__ == "__main__":
    import sys
    main(sys.argv[1:])

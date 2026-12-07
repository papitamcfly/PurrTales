# -*- coding: utf-8 -*-
r"""
Simulador de la Torre v3 (Nivel 2 rediseñado). Extiende sim2.py con los 12 elementos nuevos:

  Tiles
    ( )  Runa de Impulso ← / →     piso: al pisarla la velocidad en su dirección sube a 16 u/s
    k    Senda de Prisa            sólida solo si el gato va a >= 10 u/s en horizontal; encima no frena salvo que presiones al lado contrario
    V    Velo de Prisa             sólido salvo que lo cruces a >= 23 u/s (portal en caída, hyperdash, cañón, burbuja)
    i    Escarcha Lunar            piso sin fricción: la velocidad se conserva (la sala del hyperdash)
    / \  Espejo Arcano             sólido; refleja el rayo de la pistola 90° y lo endereza con la rejilla
    Q    Rejas rúnicas             sólidas; el Gong de Prisa las abre 3 campanadas (3.6 s)
    K    Cerradura de bronce       sólida hasta que llegas con la Llave de Bronce
  Entidades
    bubble   Burbuja de Éter       te atrapa 0.2 s, eliges dirección (8) y sales a 24 u/s sin gravedad 0.3 s; recarga el dash
    cannon   Cañón de Campana      dispara en el siguiente medio golpe (0.6 s) a 26 u/s en su dirección fija; recarga el dash
    echo     Bloque de Eco         sólido en riel; cada dash del gato lo desliza 3 tiles (18 u/s) en la dirección del dash
    gong     Gong de Prisa         golpearlo de lado a >= 23 u/s (horizontal) abre las rejas rúnicas Q durante 3.6 s
    key      Llave de Bronce       te sigue (también por los portales) y abre las cerraduras K al tocarlas
    lowgrav  Zona de Levedad       gravedad × 0.35 y caída máxima 8 u/s
    rush     Campanillas Fugaces   al tocar la primera, hay que tocar todas antes de que termine el tiempo

Los valores de aquí son la especificación para los scripts de Unity.
"""
import math
import sim as S
import sim2 as S2
from sim import DT, G, PW, PH, BASE_GS, JUMP_V, MAX_FALL, sign
from sim2 import BEAT, HALF, boxes, circle_box, Mover

# ---- valores de los elementos nuevos ----
RUNE_V = 16.0
RUNE_KEEP = 0.45          # la runa sostiene esa velocidad (sin frenado en el piso) este tiempo
HASTE_MIN = 13.0          # Senda de Prisa: sólida a partir de esta rapidez (más que el final de un dash: 12.1)
VEIL_MIN = 23.0           # Velo y Gong: rapidez mínima para cruzar / golpear
FROST_ACC = 0.25          # Escarcha: fracción de la aceleración normal
FROST_DEC = 3.0           # Escarcha: frenado sin input (u/s²)
BUBBLE_R = 0.6
BUBBLE_HOLD = 0.2
BUBBLE_V = 24.0
BUBBLE_FLY = 0.3
BUBBLE_RESPAWN = 1.0
CANNON_V = 26.0
CANNON_FLY = 0.35
CANNON_MIN_HOLD = 0.12
CANNON_RESPAWN = 0.6
ECHO_STEP = 3.0
ECHO_SPEED = 18.0
GONG_OPEN = 3 * BEAT
KEY_R = 0.7
LOWGRAV = 0.35
LOWGRAV_FALL = 8.0
RUSH_R = 0.6
MIRROR_MAX = 4


def mirror_out(ch, dx, dy):
    """El espejo endereza el rayo: sale a 90° y alineado con la rejilla (más fácil de apuntar)."""
    if abs(dx) >= abs(dy):
        up = dx > 0
        return (0.0, 1.0 if up else -1.0) if ch == "/" else (0.0, -1.0 if up else 1.0)
    right = dy > 0
    return (1.0 if right else -1.0, 0.0) if ch == "/" else (-1.0 if right else 1.0, 0.0)


class Echo(Mover):
    """Bloque de Eco: se desliza ECHO_STEP tiles en la dirección de cada dash del gato (proyectada en su riel)."""
    kind = "echo"

    def __init__(self, a, b, w, h=1.0, step=ECHO_STEP, portal=(), start=0.0):
        Mover.__init__(self, a[0], a[1], w, h, portal)
        self.a, self.b = a, b
        self.L = math.hypot(b[0] - a[0], b[1] - a[1])
        self.ax = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L)
        self.step = step
        self.s = self.target = min(max(start, 0.0), self.L)
        self.x, self.y = a[0] + self.ax[0] * self.s, a[1] + self.ax[1] * self.s

    def on_dash(self, d):
        comp = d[0] * self.ax[0] + d[1] * self.ax[1]
        if abs(comp) > 0.3:
            self.target = min(max(self.target + (1 if comp > 0 else -1) * self.step, 0.0), self.L)

    def update(self, sim, t, riding):
        dd = self.target - self.s
        st = ECHO_SPEED * DT
        self.s = self.target if abs(dd) <= st else self.s + math.copysign(st, dd)
        self.set_pos(self.a[0] + self.ax[0] * self.s, self.a[1] + self.ax[1] * self.s, t)


class DynRoom3(S2.DynRoom):
    def cell(self, cx, cy):
        c = self.raw(cx, cy)
        if c in "()i/\\":
            return "#"
        s = self.sim
        if c == "k":
            return "#" if abs(s.vx) >= HASTE_MIN - 1e-6 else "."
        if c == "V":
            return "." if s.speed() >= VEIL_MIN - 1e-6 else "#"
        if c == "Q":
            return "." if s.gates_open() else "#"
        if c == "K":
            return "." if s.lock_open else "#"
        if c in "be":
            return "."
        return S2.DynRoom.cell(self, cx, cy)


class Sim3(S2.Sim2):
    def __init__(self, room, spawn, ents):
        S2.Sim2.__init__(self, room, spawn, ents)
        self.bubbles = [dict(b, ready_t=0.0) for b in ents.get("bubbles", ())]     # x, y
        self.cannons = [dict(c, ready_t=0.0) for c in ents.get("cannons", ())]     # x, y, dx, dy
        self.gongs = list(ents.get("gongs", ()))                                    # x, y
        self.keys = [dict(k, held=False) for k in ents.get("keys", ())]            # x, y
        self.lowgrav = list(ents.get("lowgrav", ()))                                # x0, y0, x1, y1
        self.rushes = [dict(r, got=set(), t0=None, done=False) for r in ents.get("rushes", ())]
        self.gong_until = -99.0
        self.gate_wait = False
        self.lock_open = False
        self.captured = None          # ("bubble"|"cannon", dict, t_in)
        self.launch_until = -99.0
        self.launch_v = (0.0, 0.0)
        self.rune_until = -99.0
        self.rune_dir = 0
        self.beams = []               # trayectorias del rayo (para los renders)

    # ------------------------------------------------------------ estado
    def speed(self):
        return math.hypot(self.vx, self.vy)

    def gates_open(self):
        return self.t < self.gong_until or self.gate_wait

    def feet_raw(self):
        """Caracteres crudos de los tiles bajo los pies."""
        x0, y0, x1, y1 = self.aabb()
        cy = int(math.floor(y0 - 0.05))
        out = set()
        for cx in range(int(math.floor(self.x - PW * 0.45)), int(math.floor(self.x + PW * 0.45 - 1e-9)) + 1):
            out.add(self.raw(cx, cy))
        return out

    def in_lowgrav(self):
        return any(z["x0"] <= self.x <= z["x1"] and z["y0"] <= self.y <= z["y1"] for z in self.lowgrav)

    # ------------------------------------------------------------ dash (bloques de eco)
    def start_dash(self):
        if self.captured is not None:
            return
        S2.Sim2.start_dash(self)
        self.launch_until = -99.0
        for m in self.movers:
            if m.kind == "echo":
                m.on_dash(self.dash_dir)

    # ------------------------------------------------------------ rayo con espejos
    def raycast(self, ox, oy, tx, ty):
        dx, dy = tx - ox, ty - oy
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return None
        dx, dy = dx / L, dy / L
        path = [(ox, oy)]
        travelled = 0.0
        for bounce in range(MIRROR_MAX + 1):
            res = self._ray_segment(ox, oy, dx, dy, S.GUN_RANGE - travelled)
            if res is None:
                self.beams.append(path + [(ox + dx * 30, oy + dy * 30)])
                return None
            kind, data = res
            if kind == "mirror":
                cx, cy, ch, tt = data
                mx, my = cx + 0.5, cy + 0.5
                path.append((mx, my))
                travelled += tt
                dx, dy = mirror_out(ch, dx, dy)
                ox, oy = mx + dx * 0.51, my + dy * 0.51
                continue
            path.append((data[4], data[5]))
            self.beams.append(path)
            return data
        return None

    def _ray_segment(self, ox, oy, dx, dy, rng):
        cx, cy = int(math.floor(ox)), int(math.floor(oy))
        stepx = 1 if dx > 0 else -1
        stepy = 1 if dy > 0 else -1
        tmx = ((cx + (stepx > 0)) - ox) / dx if abs(dx) > 1e-12 else 1e9
        tmy = ((cy + (stepy > 0)) - oy) / dy if abs(dy) > 1e-12 else 1e9
        tdx = abs(1 / dx) if abs(dx) > 1e-12 else 1e9
        tdy = abs(1 / dy) if abs(dy) > 1e-12 else 1e9
        tt = 0.0
        grid = None
        while tt < rng:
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
            raw = self.raw(cx, cy)
            if raw in "/\\":
                grid = ("mirror", (cx, cy, raw, tt))
                break
            if raw in "HkV":
                continue
            c = self.room.cell(cx, cy)
            if c in S.SOLID or c in S.HAZARD:
                grid = ("hit", (cx, cy, n[0], n[1], ox + dx * tt, oy + dy * tt, c))
                break
        bt = tt if grid else 1e9
        best = grid
        for m in self.movers:
            hit = S2.ray_box(ox, oy, dx, dy, m.box())
            if hit and hit[0] < bt:
                bt = hit[0]
                nx, ny = hit[1]
                best = ("hit", (None, None, nx, ny, ox + dx * bt, oy + dy * bt, ("M", m)))
        return best

    # ------------------------------------------------------------ paso
    def step(self):
        inp = self.inp
        t = self.t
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

        self.update_world(t)
        if self.dead:
            return self.finish()

        # ---- atrapado en una burbuja o un cañón
        if self.captured is not None:
            self.hold_captured(t)
            self.prestep = (self.vx, self.vy)
            self.check_tower(t)
            self.check_tower3(t)
            return self.finish()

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
        if self.gate_wait and not self.over_raw("Q"):
            self.gate_wait = False

        # ---- runas de impulso
        if self.grounded and not self.dashing:
            under = self.feet_raw()
            if ")" in under and self.vx < RUNE_V:
                if self.vx < RUNE_V - 2.0:
                    self.events.append(("runa", round(t, 2)))
                self.vx = RUNE_V
                self.rune_until, self.rune_dir = t + RUNE_KEEP, 1
            elif "(" in under and self.vx > -RUNE_V:
                if self.vx > -RUNE_V + 2.0:
                    self.events.append(("runa", round(t, 2)))
                self.vx = -RUNE_V
                self.rune_until, self.rune_dir = t + RUNE_KEEP, -1

        launching = t < self.launch_until and not self.dashing
        if self.dashing:
            if not self.grounded:
                self.dash_air += DT
            buffered = t - self.last_jump_pressed <= S.BUFFER
            done = False
            if buffered:
                touches_ground = self.grounded or t - self.last_grounded <= S.COYOTE
                valid = self.dash_dir[1] < -0.1 or (touches_ground and abs(self.dash_dir[0]) > 0.1)
                from_air = self.dash_in_air and self.dash_air >= S2.WAVEDASH_MIN_AIR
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
                self.pending_cut = False
                self.wall_sliding = False
                self.gs = 0.0
                self.vx = self.dash_dir[0] * self.dash_speed
                self.vy = self.dash_dir[1] * self.dash_speed
                if t >= self.dash_end_t - 1e-9:
                    self.end_dash()
        elif launching:
            self.gs = 0.0
            self.vx, self.vy = self.launch_v
            self.pending_cut = False
            self.jump_rising = False
            # salto permitido al tocar suelo durante el lanzamiento (conserva la velocidad horizontal)
            if t - self.last_jump_pressed <= S.BUFFER and self.grounded:
                self.launch_until = -99.0
                self.player_move(t, inp)
        if not self.dashing and not launching:
            self.player_move(t, inp)
            if self.in_lowgrav():
                self.gs *= LOWGRAV
                if self.vy < -LOWGRAV_FALL:
                    self.vy = -LOWGRAV_FALL

        self.prestep = (self.vx, self.vy)
        self.vy -= G * self.gs * DT
        self.apply_wind(t)
        lv = (self.vx, self.vy)
        self.move_axis(self.vx * DT, 0)
        self.move_axis(0, self.vy * DT)
        if launching and (abs(self.vx - lv[0]) > 0.5 or abs(self.vy - lv[1]) > 0.5):
            self.launch_until = -99.0          # chocó: termina el lanzamiento

        before = self.teleports
        self.check_portals()
        if self.teleports > before and t < self.launch_until:
            sp = math.hypot(*self.launch_v)
            n = math.hypot(self.vx, self.vy) or 1.0
            self.launch_v = (self.vx / n * sp, self.vy / n * sp)
        self.check_entities()
        self.check_tower(t)
        self.check_tower3(t)
        if self.hazard_hit():
            self.die("pinchos")
        if self.y < -2:
            self.die("caída al vacío")
        self.check_exit()
        return self.finish()

    def player_move(self, t, inp):
        vx0 = self.vx
        self._player_move(t, inp)
        # impulso de runa: en el piso no frena mientras no presiones al lado contrario
        mx = inp.mx if abs(inp.mx) >= 0.2 else 0
        if t < self.rune_until and t >= self.hlock_until and sign(vx0) == self.rune_dir and abs(vx0) > S.MAX_RUN \
                and not (mx != 0 and sign(mx) != self.rune_dir):
            self.vx = vx0

    def _player_move(self, t, inp):
        under = self.feet_raw() if self.grounded else set()
        slick = self.grounded and ("i" in under or "k" in under)
        if not slick:
            return S2.Sim2.player_move(self, t, inp)
        # Escarcha / Senda de Prisa: sin frenado de sobrevelocidad mientras sostengas la dirección
        frost = "i" in under
        vx0 = self.vx
        mx = inp.mx if abs(inp.mx) >= 0.2 else 0
        S2.Sim2.player_move(self, t, inp)
        if t < self.hlock_until:
            return
        if not frost and abs(vx0) > S.MAX_RUN and not (mx != 0 and sign(mx) != sign(vx0)):
            self.vx = vx0                      # senda de prisa: no frena salvo que presiones al lado contrario
        elif mx != 0 and sign(mx) == sign(vx0) and abs(vx0) > S.MAX_RUN:
            self.vx = vx0
        elif frost:
            if mx == 0:
                self.vx = S.move_towards(vx0, 0.0, FROST_DEC * DT)
            else:
                target = mx * max(S.MAX_RUN, abs(vx0) if sign(mx) == sign(vx0) else 0)
                acc = S.GROUND_ACC * FROST_ACC * (S.TURN_MULT if sign(mx) != sign(vx0) and abs(vx0) > 0.01 else 1)
                self.vx = S.move_towards(vx0, target, acc * DT)

    def hold_captured(self, t):
        kind, obj, t_in = self.captured
        self.vx = self.vy = 0.0
        self.gs = 0.0
        self.dashing = False
        self.x, self.y = obj["x"], obj["y"]
        if kind == "bubble":
            if t - t_in >= BUBBLE_HOLD - 1e-9:
                d = self.dash_direction()
                self.release(d, BUBBLE_V, BUBBLE_FLY, "burbuja")
        else:
            target = math.floor((t_in + CANNON_MIN_HOLD + 1e-6) / HALF) + 1
            if math.floor((t + 1e-6) / HALF) >= target:
                self.release((obj["dx"], obj["dy"]), CANNON_V, CANNON_FLY, "cañón")

    def release(self, d, sp, fly, name):
        n = math.hypot(*d) or 1.0
        d = (d[0] / n, d[1] / n)
        self.captured = None
        self.launch_v = (d[0] * sp, d[1] * sp)
        self.vx, self.vy = self.launch_v
        self.launch_until = self.t + fly
        self.charges = max(self.charges, 1)
        self.require_air = False
        if abs(d[0]) > 0.1:
            self.facing = 1 if d[0] > 0 else -1
        self.last_grounded = -999.0
        self.jump_rising = False
        self.pending_cut = False
        self.events.append(("lanza-" + name, round(self.t, 2), (round(d[0], 2), round(d[1], 2))))

    def check_tower3(self, t):
        x0, y0, x1, y1 = self.aabb()
        box = (x0, y0, x1, y1)
        if self.captured is None:
            for b in self.bubbles:
                if t >= b["ready_t"] and circle_box(b["x"], b["y"], BUBBLE_R, *box):
                    b["ready_t"] = t + BUBBLE_HOLD + BUBBLE_RESPAWN
                    self.captured = ("bubble", b, t)
                    self.dashing = False
                    self.charges = max(self.charges, 1)
                    self.events.append(("burbuja", round(t, 2)))
                    break
            for c in self.cannons:
                if self.captured is None and t >= c["ready_t"] and boxes(box, (c["x"] - 0.5, c["y"] - 0.5, c["x"] + 0.5, c["y"] + 0.5)):
                    c["ready_t"] = t + 2.0
                    self.captured = ("cannon", c, t)
                    self.dashing = False
                    self.charges = max(self.charges, 1)
                    self.events.append(("cañón", round(t, 2)))
            for c in self.cannons:
                if self.captured is None or self.captured[1] is not c:
                    if c["ready_t"] > t + CANNON_RESPAWN and not boxes(box, (c["x"] - 0.6, c["y"] - 0.6, c["x"] + 0.6, c["y"] + 0.6)):
                        c["ready_t"] = t + CANNON_RESPAWN
        # gong de prisa
        sp = max(abs(self.vx), abs(self.prestep[0]))      # el gong se golpea de lado: cuenta la rapidez horizontal
        for g in self.gongs:
            if boxes(box, (g["x"] - 0.5, g["y"] - 0.75, g["x"] + 0.5, g["y"] + 0.75)):
                if sp >= VEIL_MIN - 1e-6:
                    if self.gong_until < t + GONG_OPEN - 0.5:
                        self.events.append(("gong", round(t, 2), round(sp, 1)))
                    self.gong_until = t + GONG_OPEN
                elif not g.get("_slow"):
                    g["_slow"] = True
                    self.events.append(("gong-lento", round(t, 2), round(sp, 1)))
        if self.gong_until > -50 and t >= self.gong_until and not self.gate_wait and self.over_raw("Q"):
            self.gate_wait = True
        # llave y cerradura
        for k in self.keys:
            if not k["held"] and math.hypot(k["x"] - self.x, k["y"] - self.y) <= KEY_R + 0.4:
                k["held"] = True
                self.events.append(("llave", round(t, 2)))
            if k["held"]:
                k["x"] += (self.x - self.facing * 0.8 - k["x"]) * 0.25
                k["y"] += (self.y + 0.5 - k["y"]) * 0.25
                if not self.lock_open and self.touch_raw(x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, "K"):
                    self.lock_open = True
                    self.events.append(("cerradura", round(t, 2)))
        # campanillas fugaces
        for r in self.rushes:
            if r["done"]:
                continue
            for i, (px, py) in enumerate(r["pts"]):
                if i not in r["got"] and circle_box(px, py, RUSH_R, *box):
                    if not r["got"]:
                        r["t0"] = t
                    r["got"].add(i)
            if r["got"] and t - r["t0"] > r["limit"]:
                r["got"] = set()
                r["t0"] = None
                self.events.append(("campanillas-tarde", round(t, 2)))
            elif len(r["got"]) == len(r["pts"]):
                r["done"] = True
                self.events.append(("campanillas", round(t, 2), round(t - r["t0"], 2)))

    def touch_raw(self, x0, y0, x1, y1, ch):
        for cx in range(int(math.floor(x0)), int(math.floor(x1 - 1e-9)) + 1):
            for cy in range(int(math.floor(y0)), int(math.floor(y1 - 1e-9)) + 1):
                if self.raw(cx, cy) == ch:
                    return True
        return False

    def check_exit(self):
        """Solo cuenta la salida por el hueco declarado (fila del piso de salida); salir por otra altura es un error de plano."""
        if self.room.exit_side == "R" and self.x > self.room.w + 0.1:
            fy = getattr(self, "exit_floor_y", None)
            feet = self.y - PH / 2
            if fy is None or fy - 0.3 <= feet <= fy + 5.0:
                self.exited = True
            else:
                self.die("salió por la derecha a otra altura (pies %.1f, hueco en %.1f)" % (feet, fy))
            return
        S.Sim.check_exit(self)

    def finish(self):
        self.t += DT
        self.trace.append((self.x, self.y))

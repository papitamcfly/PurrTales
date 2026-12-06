# -*- coding: utf-8 -*-
"""
Simulador de la física de Purr-tales (port de PlayerMovement, PlayerDash, PortalManager/PortalGun).
Sirve para comprobar que cada sala del plano se puede pasar con una solución concreta (TAS) y
que las salas "solo con portal" no se pueden pasar sin él.

Mundo: x a la derecha, y hacia ARRIBA, 1 tile = 1 unidad. La sala ASCII (fila 0 = arriba)
se convierte: el tile (c, r) ocupa x∈[c, c+1], y∈[H-r-1, H-r].
Paso fijo 0.02 s (FixedUpdate de Unity): scripts → gravedad → movimiento y colisiones → triggers.
"""
import math

DT = 0.02
G = 9.81
# ---- PlayerMovement (valores de la escena) ----
MAX_RUN = 9.0
GROUND_ACC, GROUND_DEC = 95.0, 120.0
AIR_ACC, AIR_DEC = 70.0, 40.0
TURN_MULT = 1.6
OVER_GROUND, OVER_AIR = 45.0, 6.0
BASE_GS = 3.0
JUMP_H = 3.2
JUMP_V = math.sqrt(2 * G * BASE_GS * JUMP_H)
JUMP_CUT = 0.45
FALL_MULT = 1.6
MAX_FALL = 24.0
COYOTE = 0.12
BUFFER = 0.12
WALL_CHECK = 0.08
WALL_SLIDE_MAX, WALL_SLIDE_DEC = 3.0, 80.0
WJ_X, WJ_Y = 10.0, 14.0
WJ_LOCK = 0.15
WALL_COYOTE = 0.08
GROUND_CHECK = 0.08
# ---- PlayerDash ----
DASH_SPEED = 22.0
DASH_TIME = 0.16
DASH_END = 0.55
DASH_COOLDOWN = 0.05
REDIRECT_LOCK = 0.15
# ---- Portales ----
PORTAL_W = 1.6
TRIGGER_W, TRIGGER_D = 1.44, 0.6
MIN_EXIT = 12.0
PORTAL_CD = 0.15
EXIT_BRAKE = 0.15
EXIT_CLEAR = 0.15
GUN_RANGE = 40.0
# ---- Jugador ----
PW, PH = 0.70, 0.85
# ---- Enemigos (diseño propuesto) ----
BAT_R = 0.45
# BounceCrystal.cs: caja de disparo 0.9x0.9, enfriamiento 0.25 s, bloqueo horizontal 0.2 s, velocidad 17 u/s por defecto
BOUNCE_BOX, BOUNCE_CD, BOUNCE_LOCK, BOUNCE_SPEED = 0.9, 0.25, 0.2, 17.0
BOUNCE_DIRS = {"up": (0.0, 1.0), "upright": (math.sqrt(0.5), math.sqrt(0.5)), "right": (1.0, 0.0),
               "downright": (math.sqrt(0.5), -math.sqrt(0.5)), "down": (0.0, -1.0), "downleft": (-math.sqrt(0.5), -math.sqrt(0.5)),
               "left": (-1.0, 0.0), "upleft": (-math.sqrt(0.5), math.sqrt(0.5))}
SLIME_W, SLIME_H = 0.8, 0.6
SLIME_BOUNCE = 11.0

SOLID = set("#WP")
HAZARD = set("^v<>~")


def move_towards(a, b, d):
    if abs(b - a) <= d:
        return b
    return a + math.copysign(d, b - a)


def sign(x):
    return (x > 0) - (x < 0)


class Inputs:
    def __init__(self):
        self.mx = 0
        self.my = 0
        self.jump_held = False
        self.jump_pressed = False
        self.dash_pressed = False
        self.fire = None  # ("blue"|"orange", (tx, ty)) objetivo en coordenadas de mundo


class Room:
    def __init__(self, rows, exit_side, exit_rows=None):
        self.rows = rows
        self.h = len(rows)
        self.w = len(rows[0])
        self.exit_side = exit_side

    def cell(self, cx, cy):
        """Tile en coordenadas de mundo (cx, cy enteros, cy hacia arriba)."""
        r = self.h - 1 - cy
        if cx < 0 or cx >= self.w or r < 0 or r >= self.h:
            return "."
        return self.rows[r][cx]


class Sim:
    def __init__(self, room, spawn, bats=(), slimes=(), gems=(), bounces=()):
        self.room = room
        self.x, self.y = spawn  # centro del jugador
        self.vx = self.vy = 0.0
        self.gs = BASE_GS
        self.t = 0.0
        self.inp = Inputs()
        self.facing = 1
        self.grounded = False
        self.touch_wall = False
        self.wall_side = 0
        self.wall_sliding = False
        self.last_grounded = -999.0
        self.last_jump_pressed = -999.0
        self.last_wall = -999.0
        self.last_wall_side = 0
        self.hlock_until = -999.0
        self.jump_rising = False
        self.pending_cut = False
        self.prev_jump_held = False
        # dash
        self.dashing = False
        self.dash_dir = (1.0, 0.0)
        self.dash_speed = DASH_SPEED
        self.dash_end_t = 0.0
        self.last_dash_t = -999.0
        self.charges = 1
        self.redirected = False
        # portales
        self.portals = {}  # color -> (px, py, nx, ny)
        self.portal_cd_until = -999.0
        self.prestep = (0.0, 0.0)
        self.teleports = 0
        # entidades
        self.bats = [list(b) + [True] for b in bats]      # (x, y, vivo)
        self.slimes = [list(s) + [True] for s in slimes]  # (x, y_suelo, vivo)
        self.gems = [list(g) + [False] for g in gems]
        # cristales de rebote: (cx, cy, (dx, dy), velocidad); [listo_en] se guarda aparte
        self.bounces = [list(b) + [0.0] for b in bounces]
        self.dead = False
        self.death_reason = ""
        self.exited = False
        self.trace = []

    # ------------------------------------------------------------ geometría
    def aabb(self):
        return (self.x - PW / 2, self.y - PH / 2, self.x + PW / 2, self.y + PH / 2)

    def overlaps(self, x0, y0, x1, y1, kinds):
        for cx in range(int(math.floor(x0)), int(math.floor(x1 - 1e-9)) + 1):
            for cy in range(int(math.floor(y0)), int(math.floor(y1 - 1e-9)) + 1):
                if self.room.cell(cx, cy) in kinds:
                    return True
        return False

    def solid_at(self, cx, cy, moving_down_from=None):
        c = self.room.cell(cx, cy)
        if c in SOLID:
            return True
        if c == "=" and moving_down_from is not None:
            return moving_down_from >= cy + 1 - 1e-6
        return False

    def check_ground(self):
        x0, y0, x1, y1 = self.aabb()
        w = PW * 0.9
        bx0, bx1, by0, by1 = self.x - w / 2, self.x + w / 2, y0 - GROUND_CHECK, y0
        if self.overlaps(bx0, by0, bx1, by1, SOLID):
            return True
        for cx in range(int(math.floor(bx0)), int(math.floor(bx1 - 1e-9)) + 1):
            for cy in range(int(math.floor(by0)), int(math.floor(by1 - 1e-9)) + 1):
                if self.room.cell(cx, cy) == "=" and y0 >= cy + 1 - 0.05:
                    return True
        return False

    def check_wall(self):
        x0, y0, x1, y1 = self.aabb()
        hh = PH * 0.7
        right = self.overlaps(x1, self.y - hh / 2, x1 + WALL_CHECK, self.y + hh / 2, {"W"})
        left = self.overlaps(x0 - WALL_CHECK, self.y - hh / 2, x0, self.y + hh / 2, {"W"})
        if right and left:
            return True, self.facing
        if right:
            return True, 1
        if left:
            return True, -1
        return False, 0

    # ------------------------------------------------------------ paso
    def step(self):
        inp = self.inp
        t = self.t
        # ---- Update(): input de salto/dash (PlayerMovement.Update / PlayerDash.Update) ----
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
        if inp.dash_pressed and not self.dashing and self.charges > 0 and t - self.last_dash_t >= DASH_COOLDOWN:
            self.start_dash()
        if inp.fire:
            self.fire(*inp.fire)
        inp.jump_pressed = False
        inp.dash_pressed = False
        inp.fire = None

        # ---- FixedUpdate de PlayerMovement ----
        self.grounded = self.check_ground() and self.vy <= 0.1
        self.touch_wall, self.wall_side = self.check_wall()
        if self.grounded:
            self.last_grounded = t
            self.jump_rising = False
        if self.touch_wall and not self.grounded:
            self.last_wall = t
            self.last_wall_side = self.wall_side

        if self.dashing:
            # PlayerDash.FixedUpdate
            self.gs = 0.0
            self.vx = self.dash_dir[0] * self.dash_speed
            self.vy = self.dash_dir[1] * self.dash_speed
            if t >= self.dash_end_t - 1e-9:
                self.end_dash()
        else:
            vx, vy = self.vx, self.vy
            mx = inp.mx if abs(inp.mx) >= 0.2 else 0
            if t - self.last_jump_pressed <= BUFFER:
                if t - self.last_grounded <= COYOTE:
                    vy = JUMP_V
                    self.jump_rising = True
                    self.consume_jump()
                    self.last_grounded = -999.0
                elif t - self.last_wall <= WALL_COYOTE and self.last_wall_side != 0:
                    away = -self.last_wall_side
                    vx = away * WJ_X
                    vy = WJ_Y
                    self.facing = away
                    self.jump_rising = True
                    self.consume_jump()
                    self.last_wall = -999.0
                    self.hlock_until = max(self.hlock_until, t + WJ_LOCK)
            if self.pending_cut:
                if self.jump_rising and vy > 0:
                    vy *= JUMP_CUT
                self.jump_rising = False
                self.pending_cut = False
            if vy <= 0:
                self.jump_rising = False
            if t >= self.hlock_until:
                target = mx * MAX_RUN
                has = mx != 0
                over = abs(vx) > MAX_RUN
                same = has and sign(mx) == sign(vx)
                if over and (same or not has):
                    acc = OVER_GROUND if self.grounded else OVER_AIR
                    target = sign(vx) * MAX_RUN
                    if not has and self.grounded:
                        target = 0.0
                elif has:
                    acc = GROUND_ACC if self.grounded else AIR_ACC
                    if abs(vx) > 0.01 and sign(target) != sign(vx):
                        acc *= TURN_MULT
                else:
                    acc = GROUND_DEC if self.grounded else AIR_DEC
                vx = move_towards(vx, target, acc * DT)
            pushing = self.touch_wall and mx != 0 and sign(mx) == self.wall_side
            self.wall_sliding = (not self.grounded) and pushing and vy < 0
            g = BASE_GS * (FALL_MULT if vy < 0 else 1.0)
            self.gs = g
            if self.wall_sliding:
                if vy < -WALL_SLIDE_MAX:
                    vy = move_towards(vy, -WALL_SLIDE_MAX, WALL_SLIDE_DEC * DT)
            elif vy < -MAX_FALL:
                vy = -MAX_FALL
            self.vx, self.vy = vx, vy
            # recarga del dash en el suelo
            if self.grounded and self.charges < 1 and t - self.last_dash_t > 0.02:
                self.charges = 1

        # PortalTraveler (orden 1000): velocidad previa al paso de física
        self.prestep = (self.vx, self.vy)

        # ---- Física: gravedad + movimiento con colisiones ----
        self.vy -= G * self.gs * DT
        self.move_axis(self.vx * DT, 0)
        self.move_axis(0, self.vy * DT)

        # ---- Triggers ----
        self.check_portals()
        self.check_entities()
        if self.hazard_hit():
            self.die("pinchos/ácido")
        if self.y < -2:
            self.die("caída al vacío")
        self.check_exit()
        self.t += DT
        self.trace.append((self.x, self.y))

    def hazard_hit(self):
        """Pinchos: hitbox de medio tile del lado de la base (como Celeste). Ácido: tile completo."""
        m = 0.06
        x0, y0, x1, y1 = self.aabb()
        x0, y0, x1, y1 = x0 + m, y0 + m, x1 - m, y1 - m
        for cx in range(int(math.floor(x0)), int(math.floor(x1 - 1e-9)) + 1):
            for cy in range(int(math.floor(y0)), int(math.floor(y1 - 1e-9)) + 1):
                c = self.room.cell(cx, cy)
                if c not in HAZARD:
                    continue
                hx0, hy0, hx1, hy1 = cx, cy, cx + 1, cy + 1
                if c == "^":
                    hy1 = cy + 0.5
                elif c == "v":
                    hy0 = cy + 0.5
                elif c == ">":
                    hx1 = cx + 0.5
                elif c == "<":
                    hx0 = cx + 0.5
                elif c == "~":
                    hy1 = cy + 0.85
                if x1 > hx0 and x0 < hx1 and y1 > hy0 and y0 < hy1:
                    return True
        return False

    def consume_jump(self):
        self.last_jump_pressed = -999.0
        self.pending_cut = False
        if not self.inp.jump_held:
            self.pending_cut = True

    def move_axis(self, dx, dy):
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
                    solid = self.solid_at(cx, cy, prev_bottom if sy < 0 else None)
                    if not solid:
                        continue
                    hit = True
                    if sx > 0:
                        self.x = cx - PW / 2 - 1e-6
                    elif sx < 0:
                        self.x = cx + 1 + PW / 2 + 1e-6
                    elif sy > 0:
                        self.y = cy - PH / 2 - 1e-6
                    elif sy < 0:
                        self.y = cy + 1 + PH / 2 + 1e-6
                    x0, y0, x1, y1 = self.aabb()
            if hit:
                if sx != 0:
                    self.vx = 0.0
                else:
                    self.vy = 0.0
                return

    # ------------------------------------------------------------ dash
    def dash_direction(self):
        mx, my = self.inp.mx, self.inp.my
        if math.hypot(mx, my) < 0.3:
            return (float(self.facing), 0.0)
        step = math.pi / 4
        a = round(math.atan2(my, mx) / step) * step
        return (math.cos(a), math.sin(a))

    def start_dash(self):
        d = self.dash_direction()
        self.charges -= 1
        self.dashing = True
        self.redirected = False
        self.dash_dir = d
        prev = abs(self.vx)
        same = abs(d[0]) > 0.1 and sign(d[0]) == sign(self.vx)
        self.preserved = same and prev > DASH_SPEED
        self.dash_speed = prev if self.preserved else DASH_SPEED
        self.dash_end_t = self.t + DASH_TIME
        self.last_dash_t = self.t
        self.gs = 0.0
        self.vx = d[0] * self.dash_speed
        self.vy = d[1] * self.dash_speed

    def end_dash(self):
        self.dashing = False
        if self.redirected:
            self.vx = self.dash_dir[0] * self.dash_speed
            self.vy = self.dash_dir[1] * self.dash_speed
            self.hlock_until = max(self.hlock_until, self.t + REDIRECT_LOCK)
        elif self.preserved or (not self.grounded and self.dash_speed > DASH_SPEED):
            self.vx = self.dash_dir[0] * self.dash_speed
            self.vy = self.dash_dir[1] * self.dash_speed * DASH_END
        else:
            self.vx = self.dash_dir[0] * self.dash_speed * DASH_END
            self.vy = self.dash_dir[1] * self.dash_speed * DASH_END
        self.gs = BASE_GS

    # ------------------------------------------------------------ portales
    def raycast(self, ox, oy, tx, ty):
        """Primer tile sólido/peligro que toca el rayo. Devuelve (cx, cy, nx, ny, hx, hy) o None."""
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
        while tt < GUN_RANGE:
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
            if c in SOLID or c in HAZARD:
                return (cx, cy, n[0], n[1], ox + dx * tt, oy + dy * tt, c)
        return None

    def surface_under(self, px, py, nx, ny):
        # El punto debe estar sobre una cara P expuesta con normal (nx, ny).
        inside = (math.floor(px - nx * 0.05), math.floor(py - ny * 0.05))
        outside = (math.floor(px + nx * 0.2), math.floor(py + ny * 0.2))
        return self.room.cell(*inside) == "P" and self.room.cell(*outside) not in SOLID | HAZARD

    def fire(self, color, target):
        hit = self.raycast(self.x, self.y, target[0], target[1])
        if hit is None or hit[6] != "P":
            self.trace.append(("fallo-portal", color, hit))
            return False
        cx, cy, nx, ny, hx, hy, _ = hit
        tx, ty = ny, -nx
        half = PORTAL_W * 0.5 * 0.95
        other = self.portals.get("orange" if color == "blue" else "blue")
        for i in range(0, 9):
            for sgn in ((1,) if i == 0 else (1, -1)):
                off = sgn * i * 0.1
                px, py = hx + tx * off, hy + ty * off
                ok = all(self.surface_under(px + tx * k, py + ty * k, nx, ny) for k in (0, half, -half))
                if ok and other is not None and (other[2], other[3]) == (nx, ny):
                    d = (other[0] - px, other[1] - py)
                    if abs(d[0] * tx + d[1] * ty) < PORTAL_W and abs(d[0] * nx + d[1] * ny) < 0.1:
                        ok = False
                if ok:
                    self.portals[color] = (px, py, nx, ny)
                    self.trace.append(("portal", color, (round(px, 2), round(py, 2), nx, ny)))
                    return True
        self.trace.append(("no-cabe", color, hit))
        return False

    def check_portals(self):
        if len(self.portals) < 2 or self.t < self.portal_cd_until:
            return
        x0, y0, x1, y1 = self.aabb()
        for color, (px, py, nx, ny) in list(self.portals.items()):
            tx, ty = ny, -nx
            cx, cy = px + nx * TRIGGER_D / 2, py + ny * TRIGGER_D / 2
            ex = abs(tx) * TRIGGER_W / 2 + abs(nx) * TRIGGER_D / 2
            ey = abs(ty) * TRIGGER_W / 2 + abs(ny) * TRIGGER_D / 2
            if x1 < cx - ex or x0 > cx + ex or y1 < cy - ey or y0 > cy + ey:
                continue
            ev = self.prestep if math.hypot(*self.prestep) > math.hypot(self.vx, self.vy) else (self.vx, self.vy)
            if ev[0] * nx + ev[1] * ny > 0.5:
                continue
            ox, oy, onx, ony = self.portals["orange" if color == "blue" else "blue"]
            ext = abs(onx) * PW / 2 + abs(ony) * PH / 2
            self.x = ox + onx * (ext + EXIT_CLEAR)
            self.y = oy + ony * (ext + EXIT_CLEAR)
            if self.dashing:
                self.dash_dir = (float(onx), float(ony))
                self.redirected = True
                self.vx, self.vy = onx * self.dash_speed, ony * self.dash_speed
            else:
                sp = max(math.hypot(*ev), MIN_EXIT)
                self.vx, self.vy = onx * sp, ony * sp
            self.prestep = (self.vx, self.vy)
            self.portal_cd_until = self.t + PORTAL_CD
            self.hlock_until = max(self.hlock_until, self.t + EXIT_BRAKE)
            self.charges = 1
            self.teleports += 1
            self.trace.append(("teleport", color, round(self.t, 2), (round(self.vx, 1), round(self.vy, 1))))
            return

    # ------------------------------------------------------------ entidades
    def check_entities(self):
        x0, y0, x1, y1 = self.aabb()
        for b in self.bats:
            if not b[2]:
                continue
            nx = min(max(b[0], x0), x1)
            ny = min(max(b[1], y0), y1)
            if math.hypot(nx - b[0], ny - b[1]) <= BAT_R:
                if self.dashing:
                    b[2] = False
                    self.charges = 1
                    self.trace.append(("murcielago", round(self.t, 2)))
                else:
                    self.die("murciélago")
        for s in self.slimes:
            if not s[2]:
                continue
            sx0, sx1 = s[0] - SLIME_W / 2, s[0] + SLIME_W / 2
            sy0, sy1 = s[1], s[1] + SLIME_H
            if x1 < sx0 or x0 > sx1 or y1 < sy0 or y0 > sy1:
                continue
            if self.vy <= 0 and y0 >= sy1 - 0.3:
                s[2] = False
                self.vy = SLIME_BOUNCE
                self.jump_rising = False
                self.charges = 1
                self.trace.append(("slime", round(self.t, 2)))
            elif self.dashing:
                s[2] = False
                self.trace.append(("slime-dash", round(self.t, 2)))
            else:
                self.die("slime")
        for g in self.gems:
            if not g[2] and x0 <= g[0] <= x1 and y0 - 0.3 <= g[1] <= y1 + 0.3:
                g[2] = True
        for b in self.bounces:
            if self.t < b[4]:
                continue
            h = BOUNCE_BOX / 2
            if x1 < b[0] - h or x0 > b[0] + h or y1 < b[1] - h or y0 > b[1] + h:
                continue
            b[4] = self.t + BOUNCE_CD
            dx, dy = b[2]
            if self.dashing:                      # CancelDash
                self.dashing = False
                self.redirected = False
                self.gs = BASE_GS
            self.charges = 1                      # RechargeDash
            vx, vy = self.vx, self.vy
            if abs(dx) > 0.01:
                vx = dx * b[3]
            if abs(dy) > 0.01:
                vy = dy * b[3]
            else:
                vy = max(vy, 3.5)
            self.vx, self.vy = vx, vy
            self.jump_rising = False
            self.pending_cut = False
            if abs(dx) > 0.01:
                self.hlock_until = max(self.hlock_until, self.t + BOUNCE_LOCK)
            self.trace.append(("rebote", round(self.t, 2), (round(b[0], 1), round(b[1], 1))))

    def die(self, why):
        if not self.dead:
            self.dead = True
            self.death_reason = "%s en (%.2f, %.2f) t=%.2f" % (why, self.x, self.y, self.t)

    def check_exit(self):
        side = self.room.exit_side
        if side == "R" and self.x > self.room.w + 0.1:
            self.exited = True
        elif side == "T" and self.y > self.room.h + 0.1:
            self.exited = True
        elif side == "L" and self.x < -0.1:
            self.exited = True
        elif side == "B" and self.y < 0.5 and self.x > 0:
            pass
        if side != "L" and self.x < -0.3:
            self.die("salió por la izquierda")

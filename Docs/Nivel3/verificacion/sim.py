# -*- coding: utf-8 -*-
"""
Simulador de la física de Purr-tales — Nivel 3: La Fortaleza ("Mixto · Máxima Velocidad + Jefe Final").
Réplica exacta de PlayerMovement.cs, PlayerDash.cs (incluyendo Wavedash, Hyperdash y Wall-Bounce)
y PortalManager/PortalGun, más las mecánicas exclusivas de la Fortaleza:
  - Lava arcana (~): peligro letal continuo en pisos y fosos.
  - Cráneo flotante (K): tocarlo sin dash mata; atravesarlo con dash lo destruye y recarga el dash.
  - Orbe oscuro (O): peligro/proyectil móvil letal en patrulla lineal (mata incluso durante dash).
  - Conducto de energía (E): haz/trampa de energía fija o intermitente (ciclo ON/OFF configurable).
  - Plataforma que se desmorona (D): sólida al pisarla; tiembla 0.50 s, colapsa y reaparece en 2.50 s.
  - Villano / Jefe Final (V): combate de 3 fases en Sala 19 (golpear con dash tras portales 3 veces).
  - Transiciones 2D en las 4 direcciones (L, R, B, T) y meta final (M).

Mundo: x a la derecha, y hacia ARRIBA, 1 tile = 1 unidad. La sala ASCII (fila 0 = arriba)
se convierte: el tile (c, r) ocupa x∈[c, c+1], y∈[H-r-1, H-r].
Paso fijo 0.02 s (FixedUpdate de Unity): scripts → gravedad → movimiento y colisiones → triggers.
"""
import math

DT = 0.02
G = 9.81
# ---- PlayerMovement (valores exactos de PlayerMovement.cs) ----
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
# ---- PlayerDash (valores exactos de PlayerDash.cs) ----
DASH_SPEED = 22.0
DASH_TIME = 0.16
DASH_END = 0.55
DASH_COOLDOWN = 0.05
DASH_BUFFER = 0.08
REDIRECT_LOCK = 0.15
# ---- Wavedash / Hyperdash / Wall-Bounce (PlayerDash.cs) ----
WAVEDASH_VX = 25.0
WAVEDASH_JUMP_SCALE = 0.85
WALL_BOUNCE_VY_SCALE = 1.2
WALL_WAVEDASH_VX_SCALE = 1.0
WAVEDASH_MIN_AIR = 0.05
# ---- Portales (PortalManager.cs) ----
PORTAL_W = 1.6
TRIGGER_W, TRIGGER_D = 1.44, 0.6
MIN_EXIT = 12.0
PORTAL_CD = 0.15
EXIT_BRAKE = 0.15
EXIT_CLEAR = 0.15
GUN_RANGE = 40.0
# ---- Jugador ----
PW, PH = 0.70, 0.85
# ---- Mecánicas Nivel 3: La Fortaleza ----
SKULL_R = 0.50
ORB_R = 0.36
BOSS_R = 0.95
CONDUIT_ON_DEFAULT = 1.40
CONDUIT_OFF_DEFAULT = 1.20
CRUMBLE_SHAKE = 0.50
CRUMBLE_RESPAWN = 2.50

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
        self.fire = None  # ("blue"|"orange", (tx, ty))


class Room:
    def __init__(self, rows, exit_side, goal=None):
        self.rows = rows
        self.h = len(rows)
        self.w = len(rows[0])
        self.exit_side = exit_side
        self.goal = goal

    def cell(self, cx, cy):
        """Tile en coordenadas de mundo (cx, cy enteros, cy hacia arriba)."""
        r = self.h - 1 - cy
        if cx < 0 or cx >= self.w or r < 0 or r >= self.h:
            return "."
        return self.rows[r][cx]


class DarkOrb:
    """Orbe oscuro (O) en patrulla lineal determinista (ping-pong a velocidad constante)."""
    def __init__(self, x0, y0, x1, y1, speed=3.5, phase=0.0):
        self.x0, self.y0 = float(x0), float(y0)
        self.x1, self.y1 = float(x1), float(y1)
        self.speed = float(speed)
        self.phase = float(phase)
        self.dist = math.hypot(self.x1 - self.x0, self.y1 - self.y0)
        self.x, self.y = self.pos_at(0.0)

    def pos_at(self, t):
        if self.dist < 1e-4 or self.speed <= 0:
            return self.x0, self.y0
        period = 2.0 * self.dist / self.speed
        u = ((t + self.phase) % period) / period  # [0, 1)
        f = 2.0 * u if u < 0.5 else 2.0 * (1.0 - u)
        return self.x0 + (self.x1 - self.x0) * f, self.y0 + (self.y1 - self.y0) * f

    def update(self, t):
        self.x, self.y = self.pos_at(t)


class EnergyConduit:
    """Conducto de energía (E): conjunto de celdas contiguas, fijo (off_t<=0) o pulsante."""
    def __init__(self, cid, cells, on_t=CONDUIT_ON_DEFAULT, off_t=CONDUIT_OFF_DEFAULT, phase=0.0):
        self.id = cid
        self.cells = list(cells)  # [(cx, cy), ...] en coordenadas de mundo
        self.on_t = float(on_t)
        self.off_t = float(off_t)
        self.phase = float(phase)

    def is_active(self, t):
        if self.off_t <= 1e-6:
            return True
        period = self.on_t + self.off_t
        u = (t + self.phase) % period
        return u < self.on_t


class CrumbleGroup:
    def __init__(self, gid, cells):
        self.id = gid
        self.cells = cells       # set de (cx, cy)
        self.state = "intact"    # intact | shaking | gone
        self.timer = 0.0


class BossState:
    """Jefe Final (Villano, Sala 19): 3 posiciones de vulnerabilidad, 3 golpes con dash."""
    def __init__(self, phases):
        # phases: [(x, y), (x, y), (x, y)] en coordenadas de mundo
        self.phases = [(float(px), float(py)) for (px, py) in phases]
        self.phase_idx = 0
        self.hits = 0
        self.invuln_until = -999.0
        self.defeated = False

    @property
    def pos(self):
        if self.defeated:
            return self.phases[-1]
        return self.phases[self.phase_idx]


class Sim:
    def __init__(self, room, spawn, skulls=(), orbs=(), conduits=(), gems=(), boss_phases=None, init_vel=(0.0, 0.0)):
        self.room = room
        self.x, self.y = spawn
        self.vx, self.vy = float(init_vel[0]), float(init_vel[1])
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
        self.dash_start_t = -999.0
        self.dash_started_in_air = False
        self.dash_touched_ground = False
        self.dash_air_duration = 0.0
        self.require_air_before_recharge = False
        self.last_dash_t = -999.0
        self.last_dash_pressed = -999.0
        self.charges = 1
        self.redirected = False
        self.preserved = False
        # portales
        self.portals = {}
        self.portal_cd_until = -999.0
        self.prestep = (0.0, 0.0)
        self.teleports = 0
        # plataformas que se desmoronan (agrupadas por tramo horizontal contiguo)
        self.crumble_groups = []
        self.crumble_by_cell = {}
        self._init_crumbles()
        # entidades Nivel 3
        self.skulls = [[float(k[0]), float(k[1]), True] for k in skulls]
        self.orbs = [o if isinstance(o, DarkOrb) else DarkOrb(*o) for o in orbs]
        self.conduits = list(conduits)
        self.gems = [[float(g[0]), float(g[1]), False] for g in gems]
        self.boss = BossState(boss_phases) if boss_phases else None
        self.dead = False
        self.death_reason = ""
        self.exited = False
        self.trace = []

    def _init_crumbles(self):
        gid = 0
        for cy in range(self.room.h):
            cx = 0
            while cx < self.room.w:
                if self.room.cell(cx, cy) == "D":
                    cells = set()
                    while cx < self.room.w and self.room.cell(cx, cy) == "D":
                        cells.add((cx, cy))
                        cx += 1
                    grp = CrumbleGroup(gid, cells)
                    self.crumble_groups.append(grp)
                    for cell in cells:
                        self.crumble_by_cell[cell] = grp
                    gid += 1
                else:
                    cx += 1

    # ------------------------------------------------------------ geometría
    def aabb(self):
        return (self.x - PW / 2, self.y - PH / 2, self.x + PW / 2, self.y + PH / 2)

    def is_crumble_solid(self, cx, cy):
        grp = self.crumble_by_cell.get((cx, cy))
        return grp is not None and grp.state != "gone"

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
        if c == "D":
            return self.is_crumble_solid(cx, cy)
        if c == "=" and moving_down_from is not None:
            return moving_down_from >= cy + 1 - 1e-6
        return False

    def check_ground(self, trigger_crumble=False):
        x0, y0, x1, y1 = self.aabb()
        w = PW * 0.9
        bx0, bx1, by0, by1 = self.x - w / 2, self.x + w / 2, y0 - GROUND_CHECK, y0
        hit = False
        for cx in range(int(math.floor(bx0)), int(math.floor(bx1 - 1e-9)) + 1):
            for cy in range(int(math.floor(by0)), int(math.floor(by1 - 1e-9)) + 1):
                c = self.room.cell(cx, cy)
                if c in SOLID:
                    hit = True
                elif c == "D" and self.is_crumble_solid(cx, cy) and y0 >= cy + 1 - 0.12:
                    hit = True
                    if trigger_crumble:
                        grp = self.crumble_by_cell[(cx, cy)]
                        if grp.state == "intact":
                            grp.state = "shaking"
                            grp.timer = self.t + CRUMBLE_SHAKE
                            self.trace.append(("desmorona", grp.id, round(self.t, 2)))
                elif c == "=" and y0 >= cy + 1 - 0.05:
                    hit = True
        return hit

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

        # ---- Update(): input de salto/dash/portal ----
        if inp.jump_pressed:
            self.last_jump_pressed = t
        if self.prev_jump_held and not inp.jump_held:
            self.pending_cut = True
        self.prev_jump_held = inp.jump_held
        if inp.dash_pressed:
            self.last_dash_pressed = t

        if self.dashing:
            if abs(self.dash_dir[0]) > 0.01:
                self.facing = 1 if self.dash_dir[0] > 0 else -1
        elif t >= self.hlock_until and abs(inp.mx) > 0.2:
            self.facing = 1 if inp.mx > 0 else -1

        dash_buffered = (t - self.last_dash_pressed) <= DASH_BUFFER
        if dash_buffered and not self.dashing and self.charges > 0 and t - self.last_dash_t >= DASH_COOLDOWN:
            self.last_dash_pressed = -999.0
            self.start_dash()

        if inp.fire:
            self.fire(*inp.fire)
        jump_pressed_this_step = inp.jump_pressed
        inp.jump_pressed = False
        inp.dash_pressed = False
        inp.fire = None

        # ---- Actualizar plataformas que se desmoronan ----
        for grp in self.crumble_groups:
            if grp.state == "shaking" and t >= grp.timer - 1e-9:
                grp.state = "gone"
                grp.timer = t + CRUMBLE_RESPAWN
            elif grp.state == "gone" and t >= grp.timer - 1e-9:
                grp.state = "intact"

        # ---- FixedUpdate de PlayerMovement ----
        self.grounded = self.check_ground(trigger_crumble=(self.vy <= 0.1)) and self.vy <= 0.1
        self.touch_wall, self.wall_side = self.check_wall()
        if self.grounded:
            self.last_grounded = t
            self.jump_rising = False
        if self.touch_wall and not self.grounded:
            self.last_wall = t
            self.last_wall_side = self.wall_side

        if self.dashing:
            if self.dash_started_in_air and not self.dash_touched_ground:
                if self.grounded or self.check_ground():
                    self.dash_touched_ground = True
                    self.dash_air_duration = t - self.dash_start_t
                else:
                    self.dash_air_duration = t - self.dash_start_t

            jump_req = (t - self.last_jump_pressed <= BUFFER) or jump_pressed_this_step
            cancelled = False
            if jump_req:
                touches_ground = self.grounded or self.check_ground() or (t - self.last_grounded <= COYOTE)
                valid_ground_dir = self.dash_dir[1] < -0.1 or (touches_ground and abs(self.dash_dir[0]) > 0.1)
                if touches_ground and valid_ground_dir:
                    self.execute_wavedash()
                    cancelled = True
                else:
                    tw, ws = self.check_wall()
                    touches_wall = (self.touch_wall and not self.grounded) or tw or (t - self.last_wall <= WALL_COYOTE and self.last_wall_side != 0)
                    if ws == 0:
                        ws = self.wall_side if self.wall_side != 0 else self.last_wall_side
                    if touches_wall and ws != 0:
                        self.execute_wall_wavedash(ws)
                        cancelled = True

            if not cancelled:
                self.wall_sliding = False
                self.pending_cut = False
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

            if self.require_air_before_recharge:
                if not self.grounded and not self.check_ground():
                    self.require_air_before_recharge = False
            elif self.grounded and self.charges < 1 and t - self.last_dash_t > 0.02:
                self.charges = 1

        self.prestep = (self.vx, self.vy)

        # ---- Física: gravedad + movimiento con colisiones ----
        self.vy -= G * self.gs * DT
        self.move_axis(self.vx * DT, 0)
        self.move_axis(0, self.vy * DT)

        # ---- Actualizar orbes oscuros ----
        for orb in self.orbs:
            orb.update(t + DT)

        # ---- Triggers ----
        self.check_portals()
        self.check_entities()
        why = self.hazard_hit()
        if why:
            self.die(why)
        if self.room.exit_side != "B" and self.y < -2:
            self.die("caída al vacío")
        self.check_exit()
        self.t += DT
        self.trace.append((self.x, self.y))

    def hazard_hit(self):
        m = 0.06
        x0, y0, x1, y1 = self.aabb()
        x0, y0, x1, y1 = x0 + m, y0 + m, x1 - m, y1 - m
        # 1. Tiles de peligro (pinchos y lava arcana)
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
                    return "lava arcana" if c == "~" else "pinchos"
        # 2. Conductos de energía activos
        cm = 0.12
        for cond in self.conduits:
            if not cond.is_active(self.t):
                continue
            for (cx, cy) in cond.cells:
                if x1 > cx + cm and x0 < cx + 1 - cm and y1 > cy + cm and y0 < cy + 1 - cm:
                    return "conducto de energía"
        return ""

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

    # ------------------------------------------------------------ dash / wavedash / wall-bounce
    def dash_direction(self):
        mx, my = self.inp.mx, self.inp.my
        if math.hypot(mx, my) < 0.3:
            return (float(self.facing), 0.0)
        step = math.pi / 4
        a = round(math.atan2(my, mx) / step) * step
        return (math.cos(a), math.sin(a))

    def can_wavedash_recharge(self):
        if not self.dash_started_in_air:
            return False
        air_t = self.dash_air_duration if self.dash_touched_ground else (self.t - self.dash_start_t)
        return air_t >= WAVEDASH_MIN_AIR - 1e-9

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
        self.dash_start_t = self.t
        self.dash_started_in_air = not self.grounded and not self.check_ground()
        self.dash_touched_ground = False
        self.dash_air_duration = 0.0
        self.gs = 0.0
        self.vx = d[0] * self.dash_speed
        self.vy = d[1] * self.dash_speed

    def end_dash(self):
        self.dashing = False
        self.dash_started_in_air = False
        self.dash_touched_ground = False
        self.dash_air_duration = 0.0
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

    def execute_wavedash(self):
        is_from_air = self.can_wavedash_recharge()
        self.dashing = False
        self.redirected = False
        self.last_dash_pressed = -999.0
        dir_x = sign(self.dash_dir[0]) if abs(self.dash_dir[0]) >= 0.01 else self.facing
        self.gs = BASE_GS
        self.vx = dir_x * WAVEDASH_VX
        self.vy = JUMP_V * WAVEDASH_JUMP_SCALE
        if is_from_air:
            self.charges = 1
        else:
            self.charges = 0
            self.require_air_before_recharge = True
        self.dash_started_in_air = False
        self.dash_touched_ground = False
        self.dash_air_duration = 0.0
        self.facing = int(dir_x)
        self.jump_rising = True
        self.last_grounded = -999.0
        self.consume_jump()
        self.trace.append(("wavedash" if is_from_air else "hyperdash", round(self.t, 2)))

    def execute_wall_wavedash(self, wall_side):
        is_from_air = self.can_wavedash_recharge()
        self.dashing = False
        self.redirected = False
        self.last_dash_pressed = -999.0
        away = -wall_side if wall_side != 0 else -self.facing
        is_upward = self.dash_dir[1] > 0.1
        self.gs = BASE_GS
        if is_upward:
            self.vx = away * (WAVEDASH_VX * 0.45)
            self.vy = JUMP_V * WALL_BOUNCE_VY_SCALE
        else:
            self.vx = away * (WAVEDASH_VX * WALL_WAVEDASH_VX_SCALE)
            self.vy = JUMP_V * WAVEDASH_JUMP_SCALE
        if is_from_air:
            self.charges = 1
        else:
            self.charges = 0
            self.require_air_before_recharge = True
        self.dash_started_in_air = False
        self.dash_touched_ground = False
        self.dash_air_duration = 0.0
        self.facing = away
        self.jump_rising = True
        self.last_wall = -999.0
        self.last_grounded = -999.0
        self.consume_jump()
        self.hlock_until = max(self.hlock_until, self.t + WJ_LOCK)
        self.trace.append(("wallbounce" if is_upward else "wallwavedash", round(self.t, 2)))

    # ------------------------------------------------------------ portales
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
            if c in SOLID or c in HAZARD or (c == "D" and self.is_crumble_solid(cx, cy)):
                return (cx, cy, n[0], n[1], ox + dx * tt, oy + dy * tt, c)
        return None

    def surface_under(self, px, py, nx, ny):
        inside = (math.floor(px - nx * 0.05), math.floor(py - ny * 0.05))
        outside = (math.floor(px + nx * 0.2), math.floor(py + ny * 0.2))
        out_ch = self.room.cell(*outside)
        out_blocked = (out_ch in SOLID | HAZARD)
        return self.room.cell(*inside) == "P" and not out_blocked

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
        # 1. Cráneos flotantes (K): dash destruye + recarga dash; tocar sin dash mata
        for k in self.skulls:
            if not k[2]:
                continue
            nx = min(max(k[0], x0), x1)
            ny = min(max(k[1], y0), y1)
            if math.hypot(nx - k[0], ny - k[1]) <= SKULL_R:
                if self.dashing:
                    k[2] = False
                    self.charges = 1
                    self.require_air_before_recharge = False
                    self.trace.append(("craneo", round(self.t, 2)))
                else:
                    self.die("cráneo flotante")
        # 2. Orbes oscuros (O): proyectil móvil siempre letal
        for orb in self.orbs:
            nx = min(max(orb.x, x0), x1)
            ny = min(max(orb.y, y0), y1)
            if math.hypot(nx - orb.x, ny - orb.y) <= ORB_R:
                self.die("orbe oscuro")
        # 3. Jefe Final (V): requiere golpear con dash (3 fases)
        if self.boss is not None and not self.boss.defeated and self.t >= self.boss.invuln_until:
            bx, by = self.boss.pos
            nx = min(max(bx, x0), x1)
            ny = min(max(by, y0), y1)
            if math.hypot(nx - bx, ny - by) <= BOSS_R:
                if self.dashing:
                    self.boss.hits += 1
                    self.boss.invuln_until = self.t + 0.50
                    self.charges = 1
                    self.require_air_before_recharge = False
                    self.trace.append(("boss-hit", self.boss.hits, round(self.t, 2), (round(bx, 1), round(by, 1))))
                    if self.boss.hits >= len(self.boss.phases):
                        self.boss.defeated = True
                    else:
                        self.boss.phase_idx += 1
                else:
                    self.die("villano sin dash")
        # 4. Gemas coleccionables (G)
        for g in self.gems:
            if not g[2] and x0 <= g[0] <= x1 and y0 - 0.3 <= g[1] <= y1 + 0.3:
                g[2] = True

    def die(self, why):
        if not self.dead:
            self.dead = True
            self.death_reason = "%s en (%.2f, %.2f) t=%.2f" % (why, self.x, self.y, self.t)

    def check_exit(self):
        # Si hay Jefe Final en la sala, la salida solo se desbloquea tras derrotarlo (3 golpes)
        if self.boss is not None and not self.boss.defeated:
            return
        side = self.room.exit_side
        if side == "R" and self.x > self.room.w + 0.1:
            self.exited = True
        elif side == "T" and self.y > self.room.h + 0.1:
            self.exited = True
        elif side == "L" and self.x < -0.1:
            self.exited = True
        elif side == "B" and self.y < -0.1:
            self.exited = True
        elif side == "M" and self.room.goal is not None:
            gx, gy = self.room.goal
            x0, y0, x1, y1 = self.aabb()
            if x1 >= gx - 0.6 and x0 <= gx + 0.6 and y1 >= gy - 0.6 and y0 <= gy + 0.8:
                self.exited = True

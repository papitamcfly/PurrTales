# -*- coding: utf-8 -*-
"""Helpers TAS reutilizables para las soluciones del Nivel 3: La Fortaleza."""
from plano import feet
import tas as T


def gnd(s):
    return T.grounded(s)


def air(s):
    return not T.grounded(s)


def touching(s):
    return s.touch_wall and not T.grounded(s)


def rising_done(s):
    return s.vy <= 0.5


def run_to(s, x, mx=1, timeout=6.0):
    if mx > 0:
        yield from T.until(s, lambda q: q.x >= x, mx, 0, timeout)
    else:
        yield from T.until(s, lambda q: q.x <= x, mx, 0, timeout)


def jump_at(s, x, mx=1, hold=0.5):
    yield from run_to(s, x, mx)
    yield from T.jump(s, mx, hold)
    yield from T.wait(s, 0.06)


def land(s, mx=None, timeout=5.0):
    yield from T.until(s, gnd, mx, 0, timeout)


def steer(s, tx, until_cond, timeout=6.0):
    t0 = s.t
    while not until_cond(s):
        if s.t - t0 > timeout:
            raise RuntimeError("timeout en steer t=%.2f pos=(%.2f,%.2f)" % (s.t, s.x, s.y))
        d = tx - s.x
        s.inp.mx = 0 if abs(d) < 0.12 else (1 if d > 0 else -1)
        s.inp.my = 0
        yield


def climb(s, first_side, stop, max_kicks=24):
    side = first_side
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or stop(q), side, 0, 3.5)
        if stop(s):
            return
        yield from T.jump(s, -side, 0.6)
        side = -side
        yield from T.wait(s, 0.08)


def kick_up_single(s, wall_side, stop, max_kicks=16):
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or stop(q), wall_side, 0, 3.5)
        if stop(s):
            return
        yield from T.jump(s, -wall_side, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = wall_side


def wall_bounce(s, wall_side, dash_delay=0.06, hold_t=0.55):
    """Dash vertical junto a una pared W seguido de jump-cancel para Wall-Bounce."""
    yield from T.dash(s, 0, 1, wall_side)
    yield from T.wait(s, dash_delay)
    yield from T.jump(s, -wall_side, hold_t)
    yield from T.wait(s, 0.04)


def wavedash(s, mx=1, jump_air_t=0.14, hold_t=0.55):
    """Salto corto → dash diagonal abajo → jump-cancel al tocar suelo (recarga dash)."""
    yield from T.jump(s, mx, 0.06)
    yield from T.wait(s, jump_air_t)
    yield from T.dash(s, mx, -1, mx)
    yield from T.until(s, lambda q: q.check_ground() or not q.dashing, mx, -1, 0.5)
    yield from T.jump(s, mx, hold_t)
    yield from T.wait(s, 0.04)


def hyperdash(s, mx=1, hold_t=0.55):
    """Desde el suelo: dash diagonal abajo + jump-cancel inmediato (25 u/s horizontal)."""
    yield from T.dash(s, mx, -1, mx)
    yield from T.jump(s, mx, hold_t)
    yield from T.wait(s, 0.04)


def wait_conduit_off(s, cid, margin=0.06, timeout=6.0):
    """Espera a que el conducto de energía `cid` permanezca apagado durante toda la ventana [t, t+margin]."""
    def safe(q):
        c = q.conduits[cid]
        for k in (0.0, 0.25, 0.5, 0.75, 1.0):
            if c.is_active(q.t + margin * k):
                return False
        return True
    yield from T.until(s, safe, 0, 0, timeout)


def dash_skull(s, kx, ky, approach_mx=1, lead=3.5, then_mx=None, timeout=3.0):
    """Se acerca en el aire al cráneo (kx, ky) y dispara el dash en la dirección 8-way exacta que lo atraviesa."""
    import math
    DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]

    def best_dir(q):
        dx, dy = kx - q.x, ky - q.y
        dist = math.hypot(dx, dy)
        if dist > max(lead, 3.5):
            return None
        best = None
        best_perp = 999.0
        for (ux, uy) in DIRS:
            L = math.hypot(ux, uy)
            nx, ny = ux / L, uy / L
            proj = dx * nx + dy * ny
            if proj < -0.1 or proj > 3.8:
                continue
            perp = abs(dx * ny - dy * nx)
            if perp < best_perp:
                best_perp = perp
                best = (ux, uy)
        if best is not None and (best_perp <= 0.78 or dist <= 1.8):
            return best
        return None

    t0 = s.t
    chosen = None
    while True:
        chosen = best_dir(s)
        if chosen is not None and s.charges > 0 and not s.dashing:
            break
        if s.t - t0 > timeout:
            raise RuntimeError("timeout en dash_skull(%g,%g) t=%.2f pos=(%.2f,%.2f)" % (kx, ky, s.t, s.x, s.y))
        if approach_mx != 0:
            s.inp.mx = approach_mx
        else:
            d = kx - s.x
            s.inp.mx = 0 if abs(d) < 0.25 else (1 if d > 0 else -1)
        s.inp.my = 0
        yield
    yield from T.dash(s, chosen[0], chosen[1], approach_mx if then_mx is None else then_mx)
    yield from T.until(s, lambda q: not q.dashing, approach_mx if then_mx is None else then_mx, 0, 1.0)

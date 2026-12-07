# -*- coding: utf-8 -*-
"""Mini lenguaje de soluciones (TAS) para el simulador: generadores que fijan el input cuadro a cuadro."""
import sim as S


def run(sim, script, max_t=40.0):
    gen = script(sim)
    while sim.t < max_t and not sim.dead and not sim.exited:
        rel = getattr(sim, "release_jump_at", None)
        if rel is not None and sim.t >= rel - 1e-9:
            sim.inp.jump_held = False
            sim.release_jump_at = None
        try:
            next(gen)
        except StopIteration:
            # sin más órdenes: mantener el último input unos segundos
            for _ in range(int(3.0 / S.DT)):
                if sim.dead or sim.exited:
                    break
                sim.step()
            break
        sim.step()
    return sim


def hold(sim, mx=0, my=0, t=0.0, jump=None):
    sim.inp.mx, sim.inp.my = mx, my
    if jump is not None:
        sim.inp.jump_held = jump
    n = max(1, int(round(t / S.DT)))
    for _ in range(n):
        yield


def until(sim, cond, mx=None, my=None, timeout=6.0):
    if mx is not None:
        sim.inp.mx = mx
    if my is not None:
        sim.inp.my = my
    t0 = sim.t
    while not cond(sim):
        if sim.t - t0 > timeout:
            raise RuntimeError("timeout esperando condición en t=%.2f pos=(%.2f,%.2f)" % (sim.t, sim.x, sim.y))
        yield


def jump(sim, mx=None, hold_t=0.5):
    """Presiona salto; se suelta solo a los hold_t segundos (0 = salto corto). No bloquea."""
    if mx is not None:
        sim.inp.mx = mx
    sim.inp.jump_pressed = True
    sim.inp.jump_held = True
    sim.release_jump_at = sim.t + max(S.DT, hold_t)
    yield


def dash(sim, dx, dy, then_mx=None):
    sim.inp.mx, sim.inp.my = dx, dy
    sim.inp.dash_pressed = True
    yield
    if then_mx is not None:
        sim.inp.mx = then_mx
    sim.inp.my = 0


def fire(sim, color, tx, ty):
    sim.inp.fire = (color, (tx, ty))
    yield


def wait(sim, t):
    n = max(1, int(round(t / S.DT)))
    for _ in range(n):
        yield


def grounded(sim):
    return sim.check_ground() and sim.vy <= 0.1


def apex(sim):
    return sim.vy <= 0 and not grounded(sim)

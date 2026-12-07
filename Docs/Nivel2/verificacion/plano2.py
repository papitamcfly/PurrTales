# -*- coding: utf-8 -*-
r"""
Purr-tales · Nivel 2 "La Torre" — plano tile por tile.
Cada sala se dibuja con comandos, lleva sus entidades (con parámetros) y una SOLUCIÓN (TAS) que el simulador ejecuta.

Leyenda de tiles
  # piedra (Ground)      W muro de enredadera (se escala, permite wall jump y wall bounce)
  P superficie clara     p superficie de campana (portal solo mientras suena: 1.2 s sí / 1.2 s no)
  = andamio de un sentido
  ^ v > < pinchos de hierro          r t pinchos retráctiles (r fuera en el golpe, t en el contragolpe)
  X piedra que se desmorona          u n bloques de campana azul / naranja (cada dash alterna cuál es sólido)
  g j plataformas fantasma (g visible en la campanada, j en la siguiente)
  H rejas (el gato no pasa, el rayo sí)   Z barrera arcana (cruzarla borra los portales)
  { } ballesta que dispara a la izquierda / derecha     D tablones (ahí se clavan los virotes)     Y resorte
  ( ) runa de impulso ← / →     k senda de prisa (sólida a >= 10 u/s)     V velo de prisa (se cruza a >= 23 u/s)
  i escarcha lunar (sin fricción)   / \ espejos arcanos (desvían el rayo)   Q rejas rúnicas (las abre el gong)
  K cerradura de bronce (la abre la llave)
  o orbe de éter   O orbe doble   G gema (en caras B: cascabel)   C checkpoint   M meta   . aire
Entidades con parámetros (en coordenadas de tile: columna, fila desde arriba): riel, engrane, aplastador,
contrapeso, péndulo, sierra, flama, viento, armadura, niebla, burbuja, cañón, bloque de eco, gong, llave,
zona de levedad y campanillas fugaces.
"""
import sim as S
import sim2 as S2
import sim3 as S3
import tas as T

ROOMS = []
ZONES = {"A": "Vestíbulo de Estandartes", "B": "Escalera Rota", "C": "Galerías de Guardia", "D": "Reloj del Abismo",
         "E": "Muros del Viento", "F": "Campanario"}
ZONE_TITLE = {"A": "Velocidad básica: runas, senda de prisa y portales en carrera",
              "B": "Orbes, burbujas y engranes: subir sin tocar el piso",
              "C": "Ritmo, armaduras, llave y la escuela del hyperdash",
              "D": "Portales a fondo: espejos, eco, velo, inercia y reloj",
              "E": "Wall bounce, viento, levedad y cañones",
              "F": "Síntesis, gong, persecución y la azotea"}

STATIC = "#WP=^v<>~HD"


class Room:
    def __init__(self, rid, name, zone, kind, w=24, h=14):
        self.id, self.name, self.zone, self.kind = rid, name, zone, kind
        self.w, self.h = w, h
        self.g = [["." for _ in range(w)] for _ in range(h)]
        self.ents = []
        self.entry = None
        self.exit = None
        self.skill = ""
        self.notes = []
        self.solution = None
        self.time_est = 0
        self.spawn_override = None
        self.new = []           # piezas que se presentan aquí
        self.fast = None        # ruta rápida opcional (técnica avanzada), también verificada
        self.fast_note = ""
        self.optional = False   # cara B
        self.access = ""        # desde qué sala se entra a la cara B
        self.legacy = ""        # id en el plano anterior de 32 salas
        self.beat = ""          # presentar / presionar / combinar / respiro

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

    def add(self, kind, **kw):
        e = dict(kw)
        e["type"] = kind
        if kind == "crossbow":
            self.put(e["c"], e["r"], "}" if e["dir"] > 0 else "{")
        self.ents.append(e)
        return e

    # ---- conversión ----
    def wy(self, r):
        """y de mundo del borde inferior de la fila r."""
        return self.h - r - 1

    def make_sim(self):
        H = self.h
        bats, gems, orbs, springs = [], [], [], []
        for r, row in enumerate(self.g):
            for c, ch in enumerate(row):
                if ch == "G":
                    gems.append((c + 0.5, H - r - 0.5))
                elif ch == "o":
                    orbs.append((c + 0.5, H - r - 0.5, 1))
                elif ch == "O":
                    orbs.append((c + 0.5, H - r - 0.5, 2))
                elif ch == "Y":
                    springs.append((c, H - r - 1, "up"))
                elif ch == "B":
                    bats.append((c + 0.5, H - r - 0.5))
        ents = {"gems": gems, "orbs": orbs, "springs": springs, "bats": bats, "movers": [], "pairs": [],
                "pendulums": [], "saws": [], "flames": [], "winds": [], "crossbows": [], "armors": [],
                "bubbles": [], "cannons": [], "gongs": [], "keys": [], "lowgrav": [], "rushes": []}
        for e in self.ents:
            k = e["type"]
            if k == "rail":
                pts = [(c, H - r - e.get("h", 1)) for (c, r) in e["pts"]]
                ents["movers"].append(S2.Rail(pts, e["w"], e.get("h", 1), e.get("speed", 3.0), e.get("pause", 0.3),
                                              e.get("loop", False), e.get("offset", 0.0), e.get("portal", ())))
            elif k == "gear":
                a = (e["a"][0], H - e["a"][1] - e.get("h", 1))
                b = (e["b"][0], H - e["b"][1] - e.get("h", 1))
                ents["movers"].append(S2.Gear(a, b, e["w"], e.get("h", 1), e.get("portal", ())))
            elif k == "crusher":
                ents["movers"].append(S2.Crusher(e["c"], H - e["r"] - e["h"], e["w"], e["h"]))
            elif k == "counter":
                a = S2.CWPlat(e["a"][0], H - e["a"][1] - 1, e["a"][2])
                b = S2.CWPlat(e["b"][0], H - e["b"][1] - 1, e["b"][2])
                pair = S2.CounterPair(a, b, e["travel"])
                a.pair, a.side = pair, 0
                b.pair, b.side = pair, 1
                ents["movers"] += [a, b]
            elif k == "pendulum":
                ents["pendulums"].append(dict(px=e["c"] + 0.5, py=H - e["r"] - 0.5, L=e["L"], amp=e.get("amp", 60.0),
                                              period=e.get("period", 2 * S2.BEAT), offset=e.get("offset", 0.0)))
            elif k == "saw":
                pts = [(c + 0.5, H - r - 0.5) for (c, r) in e["pts"]]
                ents["saws"].append(dict(pts=pts, speed=e.get("speed", 4.0), pause=e.get("pause", 0.0),
                                         offset=e.get("offset", 0.0), loop=e.get("loop", False), r=e.get("r", S2.SAW_R)))
            elif k == "flame":
                c, r, d, L = e["c"], e["r"], e["dir"], e.get("len", 3)
                bx, by = c + 0.5, H - r - 0.5
                hw = S2.FLAME_W / 2
                if d == "up":
                    rect = (bx - hw, by + 0.5, bx + hw, by + 0.5 + L)
                elif d == "down":
                    rect = (bx - hw, by - 0.5 - L, bx + hw, by - 0.5)
                elif d == "right":
                    rect = (bx + 0.5, by - hw, bx + 0.5 + L, by + hw)
                else:
                    rect = (bx - 0.5 - L, by - hw, bx - 0.5, by + hw)
                ents["flames"].append(dict(x0=rect[0], y0=rect[1], x1=rect[2], y1=rect[3],
                                           period=e.get("period", 2 * S2.BEAT), duty=e.get("duty", S2.BEAT),
                                           offset=e.get("offset", 0.0)))
            elif k == "wind":
                c0, r0, c1, r1 = e["rect"]
                ents["winds"].append(dict(x0=c0, x1=c1 + 1, y0=H - r1 - 1, y1=H - r0, dx=e.get("dx", 0), dy=e.get("dy", 0),
                                          speed=e.get("speed", S2.WIND_SPEED), period=e.get("period", 1.0),
                                          duty=e.get("duty", 1.0), offset=e.get("offset", 0.0)))
            elif k == "crossbow":
                ents["crossbows"].append(dict(x=e["c"], y=H - e["r"] - 1, dir=e["dir"], period=e.get("period", 2 * S2.BEAT),
                                              offset=e.get("offset", 0.0)))
            elif k == "armor":
                ents["armors"].append(dict(x0=e.get("start", e["xmin"]) + 0.5, xmin=e["xmin"] + 0.5, xmax=e["xmax"] + 0.5,
                                           y=H - e["r"], speed=e.get("speed", S2.ARMOR_SPEED), face=e.get("face", 1)))
            elif k == "fog":
                ents["fog"] = dict(y0=H - e["row"], speed=e.get("speed", S2.FOG_SPEED), delay=e.get("delay", 0.0))
            elif k == "bubble":
                ents["bubbles"].append(dict(x=e["c"] + 0.5, y=H - e["r"] - 0.5))
            elif k == "cannon":
                ents["cannons"].append(dict(x=e["c"] + 0.5, y=H - e["r"] - 0.5, dx=e["dir"][0], dy=e["dir"][1]))
            elif k == "echo":
                a = (e["a"][0], H - e["a"][1] - e.get("h", 1))
                b = (e["b"][0], H - e["b"][1] - e.get("h", 1))
                ents["movers"].append(S3.Echo(a, b, e["w"], e.get("h", 1), e.get("step", S3.ECHO_STEP), e.get("portal", ()),
                                              e.get("start", 0.0)))
            elif k == "gong":
                ents["gongs"].append(dict(x=e["c"] + 0.5, y=H - e["r"] - 0.25))
            elif k == "key":
                ents["keys"].append(dict(x=e["c"] + 0.5, y=H - e["r"] - 0.5))
            elif k == "lowgrav":
                c0, r0, c1, r1 = e["rect"]
                ents["lowgrav"].append(dict(x0=c0, x1=c1 + 1, y0=H - r1 - 1, y1=H - r0))
            elif k == "rush":
                ents["rushes"].append(dict(pts=[(c + 0.5, H - r - 0.5) for (c, r) in e["pts"]], limit=e.get("limit", 3.0)))
        side = self.exit[0] if self.exit else "R"
        room = S3.DynRoom3(self.ascii(), side)
        if self.spawn_override:
            sx, sy = self.spawn_override
        else:
            s, f = self.entry
            sx = 0.6 if s == "L" else self.w - 0.6
            sy = H - f + S.PH / 2 + 1e-3
        sim = S3.Sim3(room, (sx, sy), ents)
        if self.exit:
            sim.exit_floor_y = H - self.exit[1]
        return sim


def room(*a, **k):
    r = Room(*a, **k)
    ROOMS.append(r)
    return r


ZONE_MODULES = ["zona_a", "zona_b", "zona_c", "zona_d", "zona_e", "zona_f", "caras_b"]


def order_key(r):
    if r.optional:
        return (1, "ABCDEF".index(r.zone), r.id)
    return (0, 0, int(r.id))


# ritmo de cada sala del plano anterior dentro de su zona (las nuevas lo declaran con r.beat)
BEATS = {"01": "calentamiento", "02": "presentar", "04": "presionar", "05": "presionar", "07": "respiro",
         "08": "presentar", "10": "presionar", "11": "presentar", "12": "respiro", "13": "presionar", "14": "combinar",
         "17": "presentar", "18": "presionar", "19": "respiro", "20": "presentar", "21": "presionar", "23": "combinar",
         "24": "presentar", "26": "presionar", "27": "combinar", "28": "respiro", "30": "presionar", "31": "combinar",
         "32": "presentar", "33": "presionar", "35": "presionar", "36": "presionar", "37": "combinar",
         "38": "combinar", "40": "combinar", "41": "persecución", "42": "respiro"}


def load_all():
    """Importa todas las zonas y deja ROOMS en el orden del recorrido (camino principal y luego caras B)."""
    import importlib
    for m in ZONE_MODULES:
        importlib.import_module(m)
    ROOMS.sort(key=order_key)
    for r in ROOMS:
        if not r.beat:
            r.beat = BEATS.get(r.id, "")
    return ROOMS


def main_rooms():
    return [r for r in ROOMS if not r.optional]


# =============================================================================
# Ayudantes de soluciones
# =============================================================================
def feet(s):
    return s.y - S.PH / 2


def gnd(s):
    return T.grounded(s)


def air(s):
    return not T.grounded(s)


def run_to(s, x, mx=1, timeout=6.0):
    if mx > 0:
        yield from T.until(s, lambda q: q.x >= x, mx, 0, timeout)
    else:
        yield from T.until(s, lambda q: q.x <= x, mx, 0, timeout)


def jump_at(s, x, mx=1, hold=0.5):
    yield from run_to(s, x, mx)
    yield from T.jump(s, mx, hold)
    yield from T.wait(s, 0.06)


def land(s, mx=None, timeout=4.0):
    yield from T.until(s, gnd, mx, 0, timeout)


def rising_done(s):
    return s.vy <= 0.5


def touching(s):
    return s.touch_wall and not T.grounded(s)


def steer(s, tx, until_cond, timeout=4.0):
    t0 = s.t
    while not until_cond(s):
        if s.t - t0 > timeout:
            raise RuntimeError("timeout en steer t=%.2f pos=(%.2f,%.2f)" % (s.t, s.x, s.y))
        d = tx - s.x
        s.inp.mx = 0 if abs(d) < 0.12 else (1 if d > 0 else -1)
        s.inp.my = 0
        yield


def settle(s, x, timeout=3.0):
    """Llega a x y se queda quieto en el suelo."""
    yield from steer(s, x, lambda q: gnd(q) and abs(q.x - x) < 0.15 and abs(q.vx) < 0.3, timeout)


def climb_out(s, side, top, max_kicks=14, land_x=None):
    """Sube una pared única (W) y remata encima (top = altura de su cima)."""
    on_top = lambda q: gnd(q) and feet(q) > top - 0.1
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or on_top(q), side, 0, 3)
        if on_top(s):
            if land_x is not None:
                yield from settle(s, land_x, 2)
            return
        last = feet(s) > top - 2.2
        yield from T.jump(s, -side, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = side
        if last:
            yield from T.until(s, lambda q: feet(q) > top + 0.05 or touching(q), side, 0, 2)
            if land_x is not None and not touching(s):
                yield from steer(s, land_x, gnd, 3)
                yield from settle(s, land_x, 2)
                return
    raise RuntimeError("climb_out sin terminar")


def chimney(s, first_side, stop, max_kicks=24):
    side = first_side
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or stop(q), side, 0, 3)
        if stop(s):
            return
        yield from T.jump(s, -side, 0.6)
        side = -side
        yield from T.wait(s, 0.08)
    raise RuntimeError("chimenea sin terminar")


def wall_bounce(s, side, then_mx=0):
    """Pegado a una pared W en el aire: dash ↑ y salto en el siguiente cuadro (wall bounce)."""
    yield from T.dash(s, 0, 1)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, -side * 0 or None, 0.6)
    s.inp.mx = then_mx
    yield


def wait_phase(s, period, start, end, timeout=6.0):
    """Espera a que (t mod period) esté entre start y end (reloj de la torre)."""
    t0 = s.t
    while not (start <= (s.t % period) < end):
        if s.t - t0 > timeout:
            raise RuntimeError("timeout esperando fase")
        yield


def no_bypass(room, scripts, max_t=14):
    """Rutas alternativas que NO deberían llegar a la salida. Devuelve [(nombre, llegó)]."""
    out = []
    for name, sc in scripts:
        s = room.make_sim()
        try:
            T.run(s, sc, max_t)
        except Exception:
            pass
        out.append((name, s.exited and not s.dead))
    return out


def hop(s, x_from, x_land, hold=0.5, mx=None, timeout=4.0):
    """Corre hasta x_from, salta y se dirige a x_land hasta tocar suelo."""
    d = 1 if x_land >= x_from else -1
    yield from run_to(s, x_from, d if mx is None else mx)
    yield from T.jump(s, d, hold)
    yield from T.wait(s, 0.06)
    yield from steer(s, x_land, gnd, timeout)

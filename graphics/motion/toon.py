"""Whyforia toon kit: vivid flat 2D animation, everything drawn in code.

Puppets (v2 of graphics/puppet): several characters from one rig (head shape, hair, clothes,
accessories), arms that go in FRONT of the head when the hands are raised (fixes the 'fists through the
head' bug of the first demo), props held in a hand, procedural walk/blink/breath/talk.
Props: phones with live chat, laptop with a trading app, sofa, lamp, dog, shop, house, car, city, plane,
harbour, scam compound (walls, barbed wire, tower, dorms), phone farm, coins, bills, wallets, map pins.
Backgrounds are full-frame and always moving (clouds, lights, sea, particles) - nothing sits still > 1 s.
"""
import math
import random

import cairo

# ---------------------------------------------------------------- palette (vivid, flat)
def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


INK = hx("1B1A2E")
WHITE = hx("FFFFFF")
CREAM = hx("FFF6E5")
CORAL = hx("FF5D73")
RED = hx("F0384D")
YELLOW = hx("FFD23F")
GOLD = hx("F7B32B")
MINT = hx("3DDC97")
GREEN = hx("2EC4B6")
BLUE = hx("3A86FF")
SKY = hx("7CC6FE")
PURPLE = hx("8338EC")
VIOLET = hx("B388FF")
PINK = hx("FF70A6")
ORANGE = hx("FF9F1C")
NAVY = hx("22356B")
TEAL = hx("0FA3B1")
GREY = hx("9AA0B5")
DARK = hx("2D2A4A")
LW = 6.0   # standard outline


def rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def mix(c1, c2, u):
    return tuple(a + (b - a) * u for a, b in zip(c1, c2))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def eout(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def back(u):
    """ease-out with a small overshoot (pop-in)"""
    u = clamp(u)
    s = 1.7
    u -= 1
    return u * u * ((s + 1) * u + s) + 1


def pop(t, t0, dur=0.35):
    # never exactly 0: cairo refuses a zero scale; 1e-4 is invisible
    return max(1e-4, back((t - t0) / dur)) if t > t0 else 1e-4


def ramp(t, t0, dur):
    return ease((t - t0) / dur)


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def fill_line(ctx, col, lw=LW, a=1.0, line=INK):
    rgb(ctx, col, a)
    ctx.fill_preserve()
    rgb(ctx, line, a)
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def ellipse(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def shadow(ctx, x, y, w, a=0.16):
    ellipse(ctx, x, y, w, w * 0.13)
    rgb(ctx, INK, a)
    ctx.fill()


# ---------------------------------------------------------------- text
FONT = "Fredoka"


def text(ctx, s, x, y, size=60, col=INK, a=1.0, align="center", bold=True, outline=0.0, ocol=WHITE):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    w = ext.x_advance
    xx = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    ctx.move_to(xx, y)
    if outline > 0:
        ctx.text_path(s)
        rgb(ctx, ocol, a)
        ctx.set_line_width(outline)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
        ctx.move_to(xx, y)
    rgb(ctx, col, a)
    ctx.show_text(s)
    ctx.new_path()
    return w


def text_w(ctx, s, size=60, bold=True):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    return ctx.text_extents(s).x_advance


def wrap(ctx, s, maxw, size, bold=True):
    words, lines, cur = s.split(), [], ""
    for w in words:
        nxt = (cur + " " + w).strip()
        if text_w(ctx, nxt, size, bold) <= maxw or not cur:
            cur = nxt
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def typed(s, t, t0, cps=28):
    """typewriter: the part of s visible at time t"""
    n = int(max(0, (t - t0) * cps))
    return s[:n]


_BASE = None


def _screen(ctx):
    """overlays (captions, sources) sit on the screen, outside the camera move, so they never get cropped"""
    if _BASE is not None:
        ctx.set_matrix(_BASE)


def caption(ctx, s, t, t0=0.15, y=980, size=46, col=INK, bg=YELLOW, tilt=-1.5):
    """sticker caption that pops in and wiggles gently (never static)"""
    k = pop(t, t0, 0.4)
    if k <= 1e-3:
        return
    ctx.save()
    _screen(ctx)
    w = text_w(ctx, s, size) + 60
    ctx.translate(960, y - size * 0.35)
    ctx.rotate(math.radians(tilt + 0.6 * math.sin(t * 2.2)))
    ctx.scale(k, k)
    rrect(ctx, -w / 2 + 8, -size * 0.75 + 8, w, size * 1.5, 22)
    rgb(ctx, INK, 0.9)
    ctx.fill()
    rrect(ctx, -w / 2, -size * 0.75, w, size * 1.5, 22)
    fill_line(ctx, bg, 5)
    text(ctx, s, 0, size * 0.36, size, col)
    ctx.restore()


def source(ctx, s, a=1.0):
    """small source tag, bottom-left"""
    ctx.save()
    _screen(ctx)
    w = text_w(ctx, s, 22, False) + 30
    rrect(ctx, 34, 1030, w, 36, 18)
    rgb(ctx, WHITE, 0.85 * a)
    ctx.fill()
    text(ctx, s, 49, 1054, 22, INK, a, "left", False)
    ctx.restore()


# ---------------------------------------------------------------- camera
def camera(ctx, t, d, z0=1.0, z1=1.08, cx=960, cy=540, dx=0.0, dy=0.0, sway=1.0):
    """slow push-in/drift + a tiny handheld sway: every frame differs"""
    global _BASE
    _BASE = ctx.get_matrix()
    u = ease(t / max(d, 0.01))
    z = z0 + (z1 - z0) * u
    ox = dx * u + sway * 3.0 * math.sin(t * 0.9)
    oy = dy * u + sway * 2.0 * math.sin(t * 0.7 + 1.3)
    ctx.translate(960 + ox, 540 + oy)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


# ---------------------------------------------------------------- backgrounds
def sky(ctx, top, bottom, x0=-400, y0=-300, x1=2320, y1=1400):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bottom)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_source(g)
    ctx.fill()


def cloud(ctx, x, y, s, col=WHITE, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for cx, cy, r in ((0, 0, 50), (55, -22, 62), (118, 0, 48), (60, 18, 52)):
        ctx.new_sub_path()
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
    rgb(ctx, col, a)
    ctx.fill()
    ctx.restore()


def clouds(ctx, t, n=5, seed=1, ymin=60, ymax=330, speed=18, a=0.95, col=WHITE):
    rnd = random.Random(seed)
    for k in range(n):
        x0 = rnd.uniform(-300, 2100)
        y = rnd.uniform(ymin, ymax)
        s = rnd.uniform(0.6, 1.3)
        v = speed * rnd.uniform(0.6, 1.4)
        x = (x0 + v * t) % 2600 - 350
        cloud(ctx, x, y, s, col, a)


def hills(ctx, t, y, col, amp=40, wl=520, phase=0.0, drift=6):
    ctx.move_to(-400, 1400)
    for x in range(-400, 2341, 20):
        ctx.line_to(x, y + amp * math.sin((x + drift * t) / wl * 2 * math.pi + phase))
    ctx.line_to(2340, 1400)
    ctx.close_path()
    rgb(ctx, col)
    ctx.fill()


def sun(ctx, x, y, r, t, col=YELLOW):
    for k in range(12):
        a = k / 12 * 2 * math.pi + t * 0.25
        ctx.move_to(x + math.cos(a) * (r + 18), y + math.sin(a) * (r + 18))
        ctx.line_to(x + math.cos(a) * (r + 48 + 8 * math.sin(t * 3 + k)), y + math.sin(a) * (r + 48 + 8 * math.sin(t * 3 + k)))
    rgb(ctx, col)
    ctx.set_line_width(10)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    fill_line(ctx, col, LW)


def stars(ctx, t, n=60, seed=3, ymax=600):
    rnd = random.Random(seed)
    for k in range(n):
        x, y = rnd.uniform(0, 1920), rnd.uniform(0, ymax)
        tw = 0.5 + 0.5 * math.sin(t * rnd.uniform(1.5, 4) + k)
        ctx.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi)
        rgb(ctx, WHITE, 0.35 + 0.6 * tw)
        ctx.fill()


def confetti(ctx, t, n=40, seed=5, cols=(YELLOW, PINK, MINT, BLUE, ORANGE), area=(0, 0, 1920, 1080), fall=140):
    rnd = random.Random(seed)
    x0, y0, w, h = area
    for k in range(n):
        x = x0 + (rnd.uniform(0, w) + 30 * math.sin(t * 1.3 + k)) % w
        y = y0 + (rnd.uniform(0, h) + fall * t) % h
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(t * rnd.uniform(-3, 3) + k)
        ctx.rectangle(-7, -4, 14, 8)
        rgb(ctx, rnd.choice(cols))
        ctx.fill()
        ctx.restore()


def floor(ctx, y, col, line=True):
    ctx.rectangle(-400, y, 2720, 1400 - y)
    rgb(ctx, col)
    ctx.fill()
    if line:
        ctx.move_to(-400, y)
        ctx.line_to(2320, y)
        rgb(ctx, INK)
        ctx.set_line_width(LW)
        ctx.stroke()


def wallpaper(ctx, t, col, dots, step=70):
    ctx.rectangle(-400, -300, 2720, 1700)
    rgb(ctx, col)
    ctx.fill()
    for i in range(-6, 34):
        for j in range(-4, 20):
            x = i * step + (j % 2) * step / 2 + 6 * math.sin(t * 0.6)
            y = j * step
            ctx.arc(x, y, 5, 0, 2 * math.pi)
    rgb(ctx, dots)
    ctx.fill()


def window(ctx, x, y, w, h, t, night=False, col=SKY):
    rrect(ctx, x, y, w, h, 12)
    fill_line(ctx, NAVY if night else col)
    ctx.save()
    rrect(ctx, x, y, w, h, 12)
    ctx.clip()
    if night:
        stars(ctx, t, 18, 9, 1080)
    else:
        clouds(ctx, t, 3, 7, y + 20, y + h - 60, 12)
    ctx.restore()
    ctx.move_to(x + w / 2, y)
    ctx.line_to(x + w / 2, y + h)
    ctx.move_to(x, y + h / 2)
    ctx.line_to(x + w, y + h / 2)
    rgb(ctx, INK)
    ctx.set_line_width(LW)
    ctx.stroke()


# ---------------------------------------------------------------- puppet v2
DEFAULT = dict(x=960.0, ground=930.0, y=0.0, scale=1.0, lean=0.0, squash=1.0, head_tilt=0.0,
               lh=(-38.0, 150.0), rh=(38.0, 150.0), lbend=-18.0, rbend=18.0,
               lf=(0.0, 0.0), rf=(0.0, 0.0), look=(0.0, 0.0), brow=0.0, brow_up=0.0,
               eye_open=1.0, mouth="smile", mouth_open=0.25, walk=0.0, wave=0.0, shrug=0.0, face=0.0,
               talk=0.0, flip=1.0, sweat=0.0, legs=1.0)

CHARS = {
    # Ben: round orange character (graphics/puppet round_orange); a model, not the Whyforia mascot
    "ben": dict(skin="F2A86A", top="22356B", limb="111114", hair=None, hair_col="111114", head_rx=146, head_ry=146,
                glasses=False, cap=None, extra="ribs"),
    # Grace: the scam persona (a drawn character, not anyone's photo)
    "grace": dict(skin="F7C9A3", top="FF70A6", limb="2B1E3C", hair="bob", hair_col="6A3FA0", head_rx=128, head_ry=140,
                  glasses=False, cap=None, extra="necklace", lashes=True),
    # the worker in the compound (trafficked)
    "worker": dict(skin="D9A27A", top="0FA3B1", limb="1B1A2E", hair="short", hair_col="1B1A2E", head_rx=132, head_ry=138,
                   glasses=True, cap=None, extra="lanyard"),
    # guard
    "guard": dict(skin="C98E68", top="3D4466", limb="1B1A2E", hair="short", hair_col="1B1A2E", head_rx=140, head_ry=132,
                  glasses=False, cap="3D4466", extra="badge"),
    # Ben's daughter
    "daughter": dict(skin="F2A86A", top="FFD23F", limb="1B1A2E", hair="ponytail", hair_col="7A3E1D", head_rx=128, head_ry=132,
                     glasses=False, cap=None, extra=None, lashes=True),
}


class Puppet:
    """One rig, many characters. Arms raised above the shoulder are drawn in FRONT of the head."""

    def __init__(self, name="ben", seed=1, **over):
        spec = dict(CHARS[name])
        spec.update(over)
        self.name = name
        self.seed = seed
        self.skin = hx(spec["skin"])
        self.top = hx(spec["top"])
        self.limb = hx(spec["limb"])
        self.hair = spec["hair"]
        self.hair_col = hx(spec["hair_col"])
        self.hrx, self.hry = spec["head_rx"], spec["head_ry"]
        self.glasses = spec["glasses"]
        self.cap = hx(spec["cap"]) if spec["cap"] else None
        self.extra = spec["extra"]
        self.lashes = spec.get("lashes", False)
        self.d = dict(head_y=-318, eye_dx=58, eye_y=-334, eye_rx=46, eye_ry=54, pupil_r=16, brow_y=-406,
                      mouth_y=-250, shoulder_dx=92, shoulder_y=-188, sleeve_w=46, hip_dx=42, leg_len=128,
                      leg_w=30, shoe_rx=54, shoe_ry=27, hand_r=31, line_w=6)
        self.hold = {}

    def blink(self, t):
        period = 2.7 + (self.seed % 4) * 0.35
        ph = (t + 0.9 * self.seed) % period
        return 0.08 if ph < 0.13 else 1.0

    def resolve(self, p, t):
        p = dict(DEFAULT, **p)
        w = p["walk"]
        if w > 0:
            ph = p["x"] / 95.0 * math.pi
            s = math.sin(ph)
            p["lf"] = (p["lf"][0] + s * 30 * w, p["lf"][1] - max(0, s) * 24 * w)
            p["rf"] = (p["rf"][0] - s * 30 * w, p["rf"][1] - max(0, -s) * 24 * w)
            p["y"] = p["y"] - abs(math.cos(ph)) * 10 * w
            p["lh"] = (p["lh"][0] - s * 26 * w, p["lh"][1])
            p["rh"] = (p["rh"][0] + s * 26 * w, p["rh"][1])
        if p["wave"] > 0:
            p["rh"] = (p["rh"][0] + math.sin(t * 15) * 34 * p["wave"], p["rh"][1])
        if p["talk"] > 0 and p["mouth"] in ("smile", "o"):
            p["mouth_open"] = 0.15 + p["talk"] * (0.35 + 0.35 * math.sin(t * 17 + self.seed) * math.sin(t * 5.3))
        p["breath"] = 1 + 0.014 * math.sin(t * 2.4 + self.seed)
        p["head_tilt"] = p["head_tilt"] + 1.6 * math.sin(t * 1.1 + self.seed)   # idle life
        p["eye_open"] = p["eye_open"] * self.blink(t)
        return p

    def hand_world(self, p, side, t=0.0):
        """screen position of a hand (ignores lean); for scenes that need it"""
        p = self.resolve(p, t)
        d = self.d
        s = p["scale"] * p["flip"]
        key = "rh" if side > 0 else "lh"
        sx = side * d["shoulder_dx"] + p[key][0]
        sy = d["shoulder_y"] - p["shrug"] * 14 + p[key][1]
        hip = -(d["leg_len"] + 10)
        return p["x"] + sx * s, p["ground"] + p["y"] + (sy + hip) * abs(p["scale"]) * p["squash"]

    def _stroke2(self, ctx, path_fn, w, col):
        lw = self.d["line_w"]
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        path_fn()
        rgb(ctx, self.limb if col is None else INK)
        ctx.set_line_width(w + 2 * lw)
        ctx.stroke()
        path_fn()
        rgb(ctx, col or self.limb)
        ctx.set_line_width(w)
        ctx.stroke()

    def draw(self, ctx, p, t, hold=None):
        """hold: {'r': fn(ctx), 'l': fn(ctx)} drawn in hand-local coords (x along forearm)"""
        p = self.resolve(p, t)
        d = self.d
        s = p["scale"]
        hip_y = -(d["leg_len"] + 10)
        lift = max(0.0, -p["y"]) / 200
        if p["legs"] > 0:
            shadow(ctx, p["x"], p["ground"] + 6, 150 * s * (1 - 0.4 * lift), 0.15 * (1 - 0.5 * lift))
        ctx.save()
        ctx.translate(p["x"], p["ground"] + p["y"])
        ctx.scale(s * p["flip"] * (1 + (1 - p["squash"]) * 0.6), s * p["squash"])
        ctx.translate(0, hip_y)
        if p["legs"] > 0:
            for side, f in ((-1, p["lf"]), (1, p["rf"])):
                hxp = side * d["hip_dx"]
                ax, ay = hxp + f[0], d["leg_len"] + f[1]

                def leg(hxp=hxp, ax=ax, ay=ay):
                    ctx.move_to(hxp, -6)
                    ctx.curve_to(hxp, ay * 0.4, ax, ay * 0.6, ax, ay)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                leg()
                rgb(ctx, self.limb)
                ctx.set_line_width(d["leg_w"])
                ctx.stroke()
                ellipse(ctx, ax + side * 14, ay + 10, d["shoe_rx"], d["shoe_ry"])
                rgb(ctx, self.limb)
                ctx.fill()
        ctx.rotate(math.radians(p["lean"]))
        sh = p["shrug"] * 14
        # body
        ctx.save()
        ctx.scale(1, p["breath"])
        ctx.move_to(-92, -200 - sh)
        ctx.curve_to(-128, -150, -130, -40, -122, -6)
        ctx.curve_to(-112, 30, 112, 30, 122, -6)
        ctx.curve_to(130, -40, 128, -150, 92, -200 - sh)
        ctx.curve_to(60, -222 - sh, -60, -222 - sh, -92, -200 - sh)
        ctx.close_path()
        ctx.restore()
        fill_line(ctx, self.top, d["line_w"])
        self._extra(ctx, sh)
        # arms: decide front/back per side
        arms = []
        for side, hkey, bkey in ((-1, "lh", "lbend"), (1, "rh", "rbend")):
            sx, sy = side * d["shoulder_dx"], d["shoulder_y"] - sh
            hxx, hyy = sx + p[hkey][0], sy + p[hkey][1]
            front = hyy < sy - 40          # raised hand -> over the head
            arms.append((side, sx, sy, hxx, hyy, p[bkey], front))
        for a in arms:
            if not a[6]:
                self._arm(ctx, a, hold)
        # head
        ctx.save()
        ctx.translate(0, -200 - sh)
        ctx.rotate(math.radians(p["head_tilt"]))
        ctx.translate(0, 200)
        self._head(ctx, p, t)
        ctx.restore()
        for a in arms:
            if a[6]:
                self._arm(ctx, a, hold)
        ctx.restore()

    def _arm(self, ctx, a, hold):
        side, sx, sy, hxx, hyy, bend, front = a
        d = self.d
        mx, my = (sx + hxx) / 2, (sy + hyy) / 2
        L = math.hypot(hxx - sx, hyy - sy) or 1
        nx, ny = -(hyy - sy) / L, (hxx - sx) / L
        cx, cy = mx + nx * bend, my + ny * bend

        def sleeve():
            ctx.move_to(sx, sy)
            ctx.curve_to(cx, cy, cx, cy, hxx, hyy)
        self._stroke2(ctx, sleeve, d["sleeve_w"], self.top)
        ang = math.atan2(hyy - cy, hxx - cx)
        ctx.save()
        ctx.translate(hxx, hyy)
        ctx.rotate(ang)
        fn = (hold or {}).get("r" if side > 0 else "l")
        if fn:
            fn(ctx)
        ctx.arc(8, 0, d["hand_r"], 0, 2 * math.pi)
        rgb(ctx, self.limb)
        ctx.fill()
        ctx.arc(14, -side * 26, 12, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()

    def _extra(self, ctx, sh):
        e = self.extra
        if e == "ribs":
            for sx in (-1, 1):
                ctx.move_to(sx * 70, -150)
                ctx.curve_to(sx * 66, -120, sx * 68, -90, sx * 74, -70)
            rgb(ctx, INK)
            ctx.set_line_width(3.5)
            ctx.stroke()
        elif e == "necklace":
            ctx.arc(0, -190 - sh, 52, 0.15 * math.pi, 0.85 * math.pi)
            rgb(ctx, GOLD)
            ctx.set_line_width(6)
            ctx.stroke()
            ctx.arc(0, -134 - sh, 11, 0, 2 * math.pi)
            fill_line(ctx, GOLD, 3)
        elif e == "lanyard":
            ctx.move_to(-40, -205 - sh)
            ctx.line_to(0, -110)
            ctx.line_to(40, -205 - sh)
            rgb(ctx, RED)
            ctx.set_line_width(7)
            ctx.stroke()
            rrect(ctx, -28, -112, 56, 70, 8)
            fill_line(ctx, WHITE, 4)
            ctx.rectangle(-16, -98, 32, 8)
            rgb(ctx, GREY)
            ctx.fill()
        elif e == "badge":
            ctx.move_to(60, -150)
            for k in range(10):
                a = -math.pi / 2 + k * math.pi / 5
                r = 26 if k % 2 == 0 else 12
                ctx.line_to(60 + r * math.cos(a), -128 + r * math.sin(a))
            ctx.close_path()
            fill_line(ctx, GOLD, 3)

    def _head(self, ctx, p, t):
        d = self.d
        fx = p["face"] * 14
        hy = d["head_y"]
        # hair behind
        if self.hair == "bob":
            # back hair: a rounded cap a bit larger than the head, ending at the jaw
            ctx.move_to(-self.hrx * 1.16, hy + self.hry * 0.55)
            ctx.curve_to(-self.hrx * 1.3, hy - self.hry * 0.6, -self.hrx * 0.7, hy - self.hry * 1.18, 0, hy - self.hry * 1.16)
            ctx.curve_to(self.hrx * 0.7, hy - self.hry * 1.18, self.hrx * 1.3, hy - self.hry * 0.6, self.hrx * 1.16, hy + self.hry * 0.55)
            ctx.curve_to(self.hrx * 1.05, hy + self.hry * 0.75, self.hrx * 0.8, hy + self.hry * 0.7, self.hrx * 0.78, hy + self.hry * 0.45)
            ctx.line_to(-self.hrx * 0.78, hy + self.hry * 0.45)
            ctx.curve_to(-self.hrx * 0.8, hy + self.hry * 0.7, -self.hrx * 1.05, hy + self.hry * 0.75, -self.hrx * 1.16, hy + self.hry * 0.55)
            ctx.close_path()
            fill_line(ctx, self.hair_col)
        elif self.hair == "ponytail":
            sw = 10 * math.sin(t * 3.0)
            ctx.move_to(self.hrx * 0.7, hy - 40)
            ctx.curve_to(self.hrx + 80, hy - 60 + sw, self.hrx + 110, hy + 60, self.hrx + 60 + sw, hy + 120)
            ctx.curve_to(self.hrx + 50, hy + 40, self.hrx + 30, hy, self.hrx * 0.6, hy + 10)
            ctx.close_path()
            fill_line(ctx, self.hair_col)
        # face
        ellipse(ctx, 0, hy, self.hrx, self.hry)
        fill_line(ctx, self.skin, d["line_w"])
        # hair on top
        if self.hair in ("bob", "ponytail", "short"):
            ctx.save()
            ellipse(ctx, 0, hy, self.hrx, self.hry)
            ctx.clip()
            ctx.move_to(-self.hrx - 10, hy - 20)
            if self.hair == "short":
                ctx.curve_to(-self.hrx, hy - self.hry - 40, self.hrx, hy - self.hry - 40, self.hrx + 10, hy - 30)
                ctx.curve_to(self.hrx * 0.4, hy - self.hry * 0.55, -self.hrx * 0.2, hy - self.hry * 0.75, -self.hrx - 10, hy - 20)
            elif self.hair == "bob":
                ctx.curve_to(-self.hrx, hy - self.hry - 40, self.hrx, hy - self.hry - 40, self.hrx + 10, hy - 40)
                ctx.curve_to(self.hrx * 0.3, hy - self.hry * 0.78, -self.hrx * 0.5, hy - self.hry * 0.45, -self.hrx - 10, hy - 10)
            else:
                ctx.curve_to(-self.hrx, hy - self.hry - 40, self.hrx, hy - self.hry - 40, self.hrx + 10, hy - 10)
                ctx.curve_to(self.hrx * 0.6, hy - self.hry * 0.5, -self.hrx * 0.1, hy - self.hry * 0.62, -self.hrx - 10, hy - 20)
            ctx.close_path()
            rgb(ctx, self.hair_col)
            ctx.fill()
            ctx.restore()
            ellipse(ctx, 0, hy, self.hrx, self.hry)
            rgb(ctx, INK)
            ctx.set_line_width(d["line_w"])
            ctx.stroke()
        if self.cap:
            ctx.save()
            ctx.translate(0, hy - self.hry * 0.55)
            ctx.move_to(-self.hrx * 0.95, 10)
            ctx.curve_to(-self.hrx * 0.9, -90, self.hrx * 0.9, -90, self.hrx * 0.95, 10)
            ctx.close_path()
            fill_line(ctx, self.cap)
            rrect(ctx, -self.hrx * 1.0, -2, self.hrx * 2.15, 26, 12)
            fill_line(ctx, mix(self.cap, INK, 0.3))
            ctx.restore()
        eo = max(0.05, p["eye_open"])
        for side in (-1, 1):
            ex, ey = side * d["eye_dx"] + fx, d["eye_y"]
            rx, ry = d["eye_rx"], d["eye_ry"] * min(eo, 1.35)
            rx = rx * (1 + max(0, eo - 1) * 0.6)
            if eo < 0.3:
                ctx.move_to(ex - rx, ey)
                ctx.curve_to(ex - rx / 2, ey + 12, ex + rx / 2, ey + 12, ex + rx, ey)
                rgb(ctx, INK)
                ctx.set_line_width(7)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.stroke()
            else:
                ellipse(ctx, ex, ey, rx, ry)
                rgb(ctx, WHITE)
                ctx.fill_preserve()
                rgb(ctx, INK)
                ctx.set_line_width(5)
                ctx.stroke()
                lx, ly = p["look"]
                ctx.arc(ex + lx * (rx - 19), ey + ly * (ry - 21), d["pupil_r"], 0, 2 * math.pi)
                rgb(ctx, INK)
                ctx.fill()
                if self.lashes:
                    for k in (-1, 0, 1):
                        a = -math.pi / 2 + side * (0.5 + 0.25 * k)
                        ctx.move_to(ex + rx * 0.95 * math.cos(a), ey + ry * 0.95 * math.sin(a))
                        ctx.line_to(ex + (rx + 14) * math.cos(a), ey + (ry + 14) * math.sin(a))
                    ctx.set_line_width(4)
                    ctx.stroke()
            by = d["brow_y"] - p["brow_up"] * 20 - max(0, eo - 1) * 25
            inner, outer = by + p["brow"] * 16, by - p["brow"] * 6
            x_in, x_out = ex - side * 26, ex + side * 30
            ctx.move_to(x_out, outer)
            ctx.curve_to(ex + side * 5, by - 12, ex - side * 8, by - 10, x_in, inner)
            rgb(ctx, INK if self.hair is None else mix(self.hair_col, INK, 0.4))
            ctx.set_line_width(13 if not self.lashes else 9)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
        if self.glasses:
            for side in (-1, 1):
                ex = side * d["eye_dx"] + fx
                ctx.arc(ex, d["eye_y"], 60, 0, 2 * math.pi)
            ctx.move_to(-2 + fx, d["eye_y"] - 6)
            ctx.line_to(2 + fx, d["eye_y"] - 6)
            rgb(ctx, INK)
            ctx.set_line_width(6)
            ctx.stroke()
        if p["sweat"] > 0:
            yy = d["eye_y"] - 70 + 40 * ((t * 0.8) % 1)
            ctx.move_to(self.hrx * 0.75, yy - 22)
            ctx.curve_to(self.hrx * 0.75 + 16, yy, self.hrx * 0.75 + 12, yy + 16, self.hrx * 0.75, yy + 16)
            ctx.curve_to(self.hrx * 0.75 - 12, yy + 16, self.hrx * 0.75 - 16, yy, self.hrx * 0.75, yy - 22)
            fill_line(ctx, SKY, 3, p["sweat"])
        self._mouth(ctx, p, fx)

    def _mouth(self, ctx, p, fx):
        d = self.d
        m, o = p["mouth"], clamp(p["mouth_open"], 0.0, 1.2)
        mx, my = fx, d["mouth_y"]
        mouth_c, tongue = hx("6B1E24"), hx("E9767A")
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)

        def line():
            rgb(ctx, INK)
            ctx.set_line_width(5.5)
            ctx.stroke()
        if m == "smile" and o > 0.08:
            w, h = 54, 18 + 58 * o
            path = lambda: (ctx.move_to(mx - w, my - 10), ctx.line_to(mx + w, my - 10),
                            ctx.curve_to(mx + w, my - 10 + h * 1.2, mx - w, my - 10 + h * 1.2, mx - w, my - 10),
                            ctx.close_path())
            path()
            rgb(ctx, mouth_c)
            ctx.fill_preserve()
            ctx.save()
            ctx.clip()
            ellipse(ctx, mx + 4, my - 10 + h * 0.85, 34, 16 + 10 * o)
            rgb(ctx, tongue)
            ctx.fill()
            ctx.restore()
            path()
            line()
        elif m == "smile":
            ctx.move_to(mx - 40, my - 6)
            ctx.curve_to(mx - 15, my + 18, mx + 15, my + 18, mx + 40, my - 6)
            line()
        elif m == "o":
            ellipse(ctx, mx, my + 4, 20 + 14 * o, 14 + 34 * o)
            rgb(ctx, mouth_c)
            ctx.fill_preserve()
            line()
        elif m == "grimace":
            w, h = 54, 16 + 26 * o
            ctx.rectangle(mx - w, my - h / 2, 2 * w, h)
            rgb(ctx, WHITE)
            ctx.fill_preserve()
            line()
            ctx.move_to(mx - w, my)
            ctx.line_to(mx + w, my)
            line()
            for k in (-2, -1, 0, 1, 2):
                ctx.move_to(mx + k * 21, my - h / 2)
                ctx.line_to(mx + k * 21, my + h / 2)
            rgb(ctx, INK)
            ctx.set_line_width(3)
            ctx.stroke()
        elif m == "frown":
            ctx.move_to(mx - 34, my + 10)
            ctx.curve_to(mx - 12, my - 8, mx + 12, my - 8, mx + 34, my + 10)
            line()
        elif m == "wobble":
            ctx.move_to(mx - 36, my + 4)
            for k in range(1, 7):
                ctx.line_to(mx - 36 + k * 12, my + 4 + (7 if k % 2 else -5))
            line()
        else:
            ctx.move_to(mx - 30, my + 2)
            ctx.line_to(mx + 30, my + 2)
            line()


def inout_back(u, s=1.15):
    """ease in-out with a small wind-up before the move and a small overshoot after it"""
    u = clamp(u)
    c = s * 1.525
    if u < 0.5:
        v = 2 * u
        return (v * v * ((c + 1) * v - c)) / 2
    v = 2 * u - 2
    return (v * v * ((c + 1) * v + c) + 2) / 2


class Track:
    """keyframes [(t, {param: value})] -> pose(t); strings switch at their key.
    Limbs and body use anticipation + overshoot; hands and head trail the body by a few frames (overlap)."""

    SPRING = ("lh", "rh", "lean", "head_tilt", "y", "squash", "shrug")
    LAG = dict(lh=0.05, rh=0.07, head_tilt=0.10, look=0.04)

    def __init__(self, keys, **base):
        self.base = dict(base)
        self.per = {}
        for t, dct in sorted(keys, key=lambda k: k[0]):
            for k, v in dct.items():
                self.per.setdefault(k, []).append((t, v))

    def at(self, t):
        p = dict(self.base)
        for k, ks in self.per.items():
            tt = t - self.LAG.get(k, 0.0)
            if tt <= ks[0][0]:
                p[k] = ks[0][1]
                continue
            if tt >= ks[-1][0]:
                p[k] = ks[-1][1]
                continue
            for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
                if t0 <= tt < t1:
                    if isinstance(v0, str) or isinstance(v1, str) or v0 is None or v1 is None:
                        p[k] = v0
                        break
                    u = (tt - t0) / (t1 - t0)
                    u = inout_back(u) if (k in self.SPRING and t1 - t0 >= 0.25) else ease(u)
                    if isinstance(v0, (tuple, list)):
                        p[k] = tuple(a + (b - a) * u for a, b in zip(v0, v1))
                    else:
                        p[k] = v0 + (v1 - v0) * u
                    break
        return p


# ---------------------------------------------------------------- props
def phone(ctx, x, y, s, t, screen=None, ang=0.0, col=DARK, buzz=0.0):
    """phone centred at x,y; screen(ctx, w, h) draws in a 300x560 screen box"""
    ctx.save()
    ctx.translate(x + buzz * 6 * math.sin(t * 70), y)
    ctx.rotate(math.radians(ang + buzz * 2.5 * math.sin(t * 55)))
    ctx.scale(s, s)
    rrect(ctx, -170, -320, 340, 640, 44)
    fill_line(ctx, col, LW / max(s, 0.2) * 0.9)
    rrect(ctx, -150, -280, 300, 560, 24)
    rgb(ctx, WHITE)
    ctx.fill()
    ctx.save()
    rrect(ctx, -150, -280, 300, 560, 24)
    ctx.clip()
    ctx.translate(-150, -280)
    if screen:
        screen(ctx, 300, 560)
    ctx.restore()
    rrect(ctx, -40, -306, 80, 12, 6)
    rgb(ctx, INK)
    ctx.fill()
    ctx.restore()
    if buzz > 0:
        for k in (1, 2):
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(s, s)
            a = 0.6 * buzz * (0.5 + 0.5 * math.sin(t * 9 - k))
            ctx.arc(0, 0, 360 + k * 40, -0.4, 0.4)
            ctx.new_sub_path()
            ctx.arc(0, 0, 360 + k * 40, math.pi - 0.4, math.pi + 0.4)
            rgb(ctx, ORANGE, a)
            ctx.set_line_width(10)
            ctx.stroke()
            ctx.restore()


def chat_screen(msgs, t, head="Grace", head_col=PINK, avatar=True, bg=hx("EAF4FF")):
    """msgs: [(t_show, side 'in'/'out', text)]; typing dots before each incoming message"""
    def draw(ctx, w, h):
        rgb(ctx, bg)
        ctx.rectangle(0, 0, w, h)
        ctx.fill()
        ctx.rectangle(0, 0, w, 70)
        rgb(ctx, head_col)
        ctx.fill()
        if avatar:
            ctx.arc(40, 38, 20, 0, 2 * math.pi)
            fill_line(ctx, hx("FFE0EC"), 3)
        text(ctx, head, 72 if avatar else 20, 47, 26, WHITE, 1, "left")
        y = 92
        shown = [m for m in msgs if t >= m[0]]
        blocks = []
        for tm, side, s in shown:
            lines = wrap(ctx, s, w - 90, 20, False)
            blocks.append((tm, side, lines))
        total = sum(len(b[2]) * 26 + 26 for b in blocks)
        y = min(92, h - 30 - total)
        for tm, side, lines in blocks:
            bh = len(lines) * 26 + 14
            bw = max(text_w(ctx, ln, 20, False) for ln in lines) + 28
            k = pop(t, tm, 0.3)
            bx = 14 if side == "in" else w - 14 - bw
            ctx.save()
            ctx.translate(bx + (0 if side == "in" else bw), y)
            ctx.scale(k, k)
            ctx.translate(-(0 if side == "in" else bw), 0)
            rrect(ctx, 0, 0, bw, bh, 14)
            rgb(ctx, WHITE if side == "in" else hx("C8F7C5"))
            ctx.fill_preserve()
            rgb(ctx, INK, 0.25)
            ctx.set_line_width(2)
            ctx.stroke()
            for i, ln in enumerate(lines):
                text(ctx, ln, 14, 26 + i * 26, 20, INK, 1, "left", False)
            ctx.restore()
            y += bh + 12
        nxt = [m for m in msgs if m[0] > t and m[1] == "in" and m[0] - t < 1.2]
        if nxt:
            rrect(ctx, 14, min(y, h - 50), 74, 36, 18)
            rgb(ctx, WHITE)
            ctx.fill()
            for k in range(3):
                a = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * 9 - k * 0.9))
                ctx.arc(34 + k * 17, min(y, h - 50) + 18, 5, 0, 2 * math.pi)
                rgb(ctx, GREY, a)
                ctx.fill()
    return draw


def sofa(ctx, x, y, s=1.0, col=CORAL):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -330, -230, 660, 180, 40)
    fill_line(ctx, col)
    rrect(ctx, -380, -110, 760, 120, 40)
    fill_line(ctx, mix(col, WHITE, 0.15))
    for sx in (-1, 1):
        rrect(ctx, sx * 380 - 60, -190, 120, 210, 50)
        fill_line(ctx, mix(col, INK, 0.12))
    for sx in (-300, 280):
        ctx.rectangle(sx, 10, 20, 40)
        fill_line(ctx, INK, 3)
    ctx.restore()


def lamp(ctx, x, y, t, on=1.0):
    ctx.move_to(x, y)
    ctx.line_to(x, y - 330)
    rgb(ctx, INK)
    ctx.set_line_width(8)
    ctx.stroke()
    ellipse(ctx, x, y, 60, 14)
    fill_line(ctx, DARK, 4)
    fl = 0.85 + 0.15 * math.sin(t * 7) * math.sin(t * 2.3)
    g = cairo.RadialGradient(x, y - 300, 10, x, y - 200, 380)
    g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.45 * on * fl)
    g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
    ctx.set_source(g)
    ctx.arc(x, y - 220, 380, 0, 2 * math.pi)
    ctx.fill()
    ctx.move_to(x - 70, y - 300)
    ctx.line_to(x + 70, y - 300)
    ctx.line_to(x + 40, y - 400)
    ctx.line_to(x - 40, y - 400)
    ctx.close_path()
    fill_line(ctx, YELLOW)


def dog(ctx, x, y, s, t, col=hx("E0A458"), face=1.0):
    """face: +1 head to +x, -1 head to -x (values in between squash through a turn)"""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * (face if abs(face) > 0.05 else 0.05), s)
    wag = 0.6 * math.sin(t * 12)
    ctx.save()
    ctx.translate(-110, -90)
    ctx.rotate(-0.9 + wag)
    rrect(ctx, -12, -70, 24, 80, 12)
    fill_line(ctx, col, 5)
    ctx.restore()
    ellipse(ctx, 0, -80, 120, 70)
    fill_line(ctx, col)
    for lx in (-70, -30, 40, 80):
        rrect(ctx, lx - 14, -40, 28, 50, 12)
        fill_line(ctx, col, 5)
    hy = -170 + 6 * math.sin(t * 3)
    ellipse(ctx, 110, hy, 70, 62)
    fill_line(ctx, col)
    ellipse(ctx, 70, hy - 20, 26, 48)
    fill_line(ctx, mix(col, INK, 0.35), 5)
    ellipse(ctx, 160, hy + 14, 18, 14)
    rgb(ctx, INK)
    ctx.fill()
    ctx.arc(118, hy - 14, 9, 0, 2 * math.pi)
    ctx.fill()
    ctx.move_to(150, hy + 34)
    ctx.curve_to(150, hy + 60 + 8 * abs(math.sin(t * 6)), 130, hy + 60, 132, hy + 36)
    rgb(ctx, hx("FF7B9C"))
    ctx.fill()
    ctx.restore()


def shop(ctx, x, y, t, sign="HARDWARE", col=MINT):
    ctx.save()
    ctx.translate(x, y)
    rrect(ctx, -330, -440, 660, 440, 10)
    fill_line(ctx, col)
    # awning stripes
    for k in range(8):
        ctx.rectangle(-350 + k * 87.5, -420, 87.5, 70)
        rgb(ctx, WHITE if k % 2 else RED)
        ctx.fill()
    ctx.move_to(-350, -350)
    for k in range(9):
        ctx.arc(-350 + 43.75 + k * 87.5, -350, 43.75, 0, math.pi)
    rgb(ctx, INK)
    ctx.set_line_width(5)
    ctx.stroke()
    rrect(ctx, -250, -500, 500, 90, 16)
    fill_line(ctx, YELLOW)
    text(ctx, sign, 0, -438, 54, INK)
    rrect(ctx, -280, -300, 260, 220, 10)
    fill_line(ctx, SKY)
    for k in range(3):   # tools in the window, swinging
        ctx.save()
        ctx.translate(-220 + k * 70, -290)
        ctx.rotate(0.15 * math.sin(t * 2 + k))
        ctx.move_to(0, 0)
        ctx.line_to(0, 90)
        rgb(ctx, INK)
        ctx.set_line_width(4)
        ctx.stroke()
        rrect(ctx, -18, 90, 36, 50, 8)
        fill_line(ctx, (ORANGE, PURPLE, RED)[k], 4)
        ctx.restore()
    rrect(ctx, 60, -280, 180, 280, 10)
    fill_line(ctx, hx("8D5A3B"))
    ctx.arc(210, -140, 10, 0, 2 * math.pi)
    rgb(ctx, GOLD)
    ctx.fill()
    ctx.restore()


def house(ctx, x, y, s, t, col=hx("FFB4A2"), roof=hx("6D597A"), lit=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rectangle(-200, -260, 400, 260)
    fill_line(ctx, col)
    ctx.move_to(-240, -250)
    ctx.line_to(0, -440)
    ctx.line_to(240, -250)
    ctx.close_path()
    fill_line(ctx, roof)
    ctx.rectangle(110, -420, 50, 110)
    fill_line(ctx, roof)
    for k in range(3):   # chimney smoke
        u = (t * 0.5 + k / 3) % 1
        ctx.arc(135 + 20 * math.sin(u * 6 + k), -430 - u * 160, 16 + u * 22, 0, 2 * math.pi)
        rgb(ctx, WHITE, 0.7 * (1 - u))
        ctx.fill()
    for wx in (-140, 60):
        rrect(ctx, wx, -200, 80, 80, 8)
        fill_line(ctx, mix(SKY, YELLOW, lit))
    rrect(ctx, -40, -150, 80, 150, 8)
    fill_line(ctx, hx("8D5A3B"))
    ctx.restore()


def car(ctx, x, y, s, t, col=BLUE, speed=1.0, flip=1):
    ctx.save()
    ctx.translate(x, y + 3 * math.sin(t * 14) * speed)
    ctx.scale(-s * flip, s)   # drawn facing -x; flip=1 now faces +x (direction of travel)
    ctx.move_to(-220, -50)
    ctx.line_to(-200, -120)
    ctx.line_to(-90, -130)
    ctx.line_to(-40, -210)
    ctx.line_to(110, -210)
    ctx.line_to(170, -130)
    ctx.line_to(230, -110)
    ctx.line_to(235, -50)
    ctx.close_path()
    fill_line(ctx, col)
    ctx.move_to(-25, -195)
    ctx.line_to(30, -195)
    ctx.line_to(30, -135)
    ctx.line_to(-70, -135)
    ctx.close_path()
    fill_line(ctx, SKY, 4)
    ctx.move_to(50, -195)
    ctx.line_to(100, -195)
    ctx.line_to(145, -135)
    ctx.line_to(50, -135)
    ctx.close_path()
    fill_line(ctx, SKY, 4)
    for wx in (-130, 140):
        ctx.save()
        ctx.translate(wx, -45)
        ctx.rotate(t * 9 * speed)
        ctx.arc(0, 0, 46, 0, 2 * math.pi)
        fill_line(ctx, INK)
        ctx.arc(0, 0, 20, 0, 2 * math.pi)
        rgb(ctx, GREY)
        ctx.fill()
        ctx.rectangle(-3, -20, 6, 40)
        rgb(ctx, INK)
        ctx.fill()
        ctx.restore()
    if speed > 0:
        for k in range(3):
            yy = -150 + k * 40
            ctx.move_to(260 + 30 * k, yy)   # behind the car (local +x = rear after the flip)
            ctx.line_to(330 + 40 * k + 20 * math.sin(t * 8 + k), yy)
        rgb(ctx, INK, 0.5)
        ctx.set_line_width(6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.restore()


def building(ctx, x, y, w, h, t, col, win=YELLOW, seed=1, night=False):
    rrect(ctx, x, y - h, w, h, 6)
    fill_line(ctx, col)
    rnd = random.Random(seed)
    cols = max(1, int((w - 30) // 46))
    rows = max(1, int((h - 40) // 58))
    for i in range(cols):
        for j in range(rows):
            on = rnd.random() < 0.55
            fl = 1.0 if not night else (0.6 + 0.4 * math.sin(t * rnd.uniform(0.5, 2) + i + j))
            ctx.rectangle(x + 22 + i * 46, y - h + 26 + j * 58, 26, 34)
            rgb(ctx, win if on else mix(col, INK, 0.25), fl if on else 1)
            ctx.fill()


def city(ctx, t, base=880, night=False, seed=2, cols=(PURPLE, BLUE, TEAL, PINK, NAVY)):
    rnd = random.Random(seed)
    x = -200
    k = 0
    while x < 2120:
        w = rnd.uniform(140, 260)
        h = rnd.uniform(280, 640)
        building(ctx, x, base, w, h, t, rnd.choice(cols), YELLOW if night else hx("D6F0FF"), seed + k, night)
        x += w + rnd.uniform(10, 40)
        k += 1


def plane(ctx, x, y, s, t, col=WHITE, ang=-6, flip=1):
    """nose points +x (flip=-1: nose to -x)"""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(ang + 2 * math.sin(t * 2)))
    ctx.scale(s * flip, s)
    rrect(ctx, -200, -36, 400, 72, 36)
    fill_line(ctx, col)
    ctx.move_to(-20, 0)
    ctx.line_to(60, 150)
    ctx.line_to(110, 150)
    ctx.line_to(70, 0)
    ctx.close_path()
    fill_line(ctx, BLUE)
    ctx.move_to(-170, -20)
    ctx.line_to(-210, -110)
    ctx.line_to(-160, -110)
    ctx.line_to(-120, -20)
    ctx.close_path()
    fill_line(ctx, BLUE)
    for k in range(6):
        ctx.arc(-90 + k * 45, -6, 10, 0, 2 * math.pi)
        rgb(ctx, SKY)
        ctx.fill()
    ctx.restore()


def palm(ctx, x, y, s, t, col=MINT):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    sway = 0.06 * math.sin(t * 1.5 + x)
    ctx.move_to(0, 0)
    ctx.curve_to(10, -120, 30 + 40 * sway * 10, -240, 20 + 300 * sway, -330)
    rgb(ctx, hx("8D5A3B"))
    ctx.set_line_width(26)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    tx, ty = 20 + 300 * sway, -330
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.55 + sway * 3
        ctx.move_to(tx, ty)
        ctx.curve_to(tx + 90 * math.cos(a - 0.4), ty + 90 * math.sin(a - 0.4) - 20,
                     tx + 170 * math.cos(a), ty + 170 * math.sin(a), tx + 200 * math.cos(a + 0.25), ty + 200 * math.sin(a + 0.25) + 50)
        rgb(ctx, col)
        ctx.set_line_width(28)
        ctx.stroke()
    ctx.restore()


def wall(ctx, x0, x1, y, h, t, col=hx("8E8BA8"), wire=True):
    ctx.rectangle(x0, y - h, x1 - x0, h)
    fill_line(ctx, col)
    for bx in range(int(x0), int(x1), 90):
        ctx.move_to(bx, y - h)
        ctx.line_to(bx, y)
    rgb(ctx, INK, 0.25)
    ctx.set_line_width(3)
    ctx.stroke()
    if wire:
        yy = y - h - 34
        for bx in range(int(x0), int(x1), 120):
            ctx.move_to(bx, y - h)
            ctx.line_to(bx, yy - 20)
        rgb(ctx, INK)
        ctx.set_line_width(5)
        ctx.stroke()
        for row in (0, 1):
            ctx.move_to(x0, yy + row * 18)
            for xx in range(int(x0), int(x1), 24):
                ctx.line_to(xx + 12, yy + row * 18 + (10 if (xx // 24) % 2 else -10))
            ctx.set_line_width(3)
            rgb(ctx, hx("C7C9D9"))
            ctx.stroke()
            for xx in range(int(x0), int(x1), 48):   # barbs
                ctx.move_to(xx - 7, yy + row * 18 - 7)
                ctx.line_to(xx + 7, yy + row * 18 + 7)
                ctx.move_to(xx + 7, yy + row * 18 - 7)
                ctx.line_to(xx - 7, yy + row * 18 + 7)
            rgb(ctx, INK)
            ctx.set_line_width(3)
            ctx.stroke()


def tower(ctx, x, y, t, col=hx("5A5675")):
    ctx.move_to(x - 70, y)
    ctx.line_to(x - 40, y - 420)
    ctx.move_to(x + 70, y)
    ctx.line_to(x + 40, y - 420)
    for k in range(5):
        yy = y - 80 * k
        ctx.move_to(x - 70 + 6 * k, yy)
        ctx.line_to(x + 40 - 6 * k, yy - 80)
    rgb(ctx, INK)
    ctx.set_line_width(8)
    ctx.stroke()
    rrect(ctx, x - 90, y - 520, 180, 110, 10)
    fill_line(ctx, col)
    ctx.move_to(x - 110, y - 520)
    ctx.line_to(x, y - 590)
    ctx.line_to(x + 110, y - 520)
    ctx.close_path()
    fill_line(ctx, mix(col, INK, 0.3))
    # sweeping searchlight (screen angles, pointing down and sideways)
    a = math.radians(130 + 35 * math.sin(t * 0.8))
    ox, oy, L = x, y - 470, 1500
    ctx.move_to(ox, oy)
    ctx.line_to(ox + L * math.cos(a - 0.1), oy + L * math.sin(a - 0.1))
    ctx.line_to(ox + L * math.cos(a + 0.1), oy + L * math.sin(a + 0.1))
    ctx.close_path()
    g = cairo.LinearGradient(ox, oy, ox + L * math.cos(a), oy + L * math.sin(a))
    g.add_color_stop_rgba(0, 1, 1, 0.75, 0.45)
    g.add_color_stop_rgba(1, 1, 1, 0.75, 0)
    ctx.set_source(g)
    ctx.fill()
    ctx.arc(x, y - 470, 22, 0, 2 * math.pi)
    fill_line(ctx, YELLOW, 4)


def dorm(ctx, x, y, w, h, t, col=hx("B8B5CF"), seed=4):
    ctx.rectangle(x, y - h, w, h)
    fill_line(ctx, col)
    rnd = random.Random(seed)
    for i in range(int(w // 70)):
        for j in range(int(h // 80)):
            on = rnd.random() < 0.7
            fl = 0.7 + 0.3 * math.sin(t * rnd.uniform(0.6, 2.5) + i * 3 + j)
            ctx.rectangle(x + 20 + i * 70, y - h + 24 + j * 80, 36, 44)
            rgb(ctx, YELLOW if on else DARK, fl if on else 1)
            ctx.fill()
            for b in range(3):   # bars
                ctx.move_to(x + 28 + i * 70 + b * 10, y - h + 24 + j * 80)
                ctx.line_to(x + 28 + i * 70 + b * 10, y - h + 68 + j * 80)
            rgb(ctx, INK)
            ctx.set_line_width(2.5)
            ctx.stroke()


def coin(ctx, x, y, r, t=0.0, spin=0.0, col=GOLD, sym="$"):
    sq = abs(math.cos(spin)) if spin else 1.0
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(sq, 0.08), 1)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    fill_line(ctx, col, max(3, r * 0.12))
    ctx.arc(0, 0, r * 0.72, 0, 2 * math.pi)
    rgb(ctx, INK, 0.35)
    ctx.set_line_width(max(2, r * 0.06))
    ctx.stroke()
    if sq > 0.4:
        text(ctx, sym, 0, r * 0.36, r * 1.0, INK)
    ctx.restore()


def bill(ctx, x, y, s, ang=0.0, col=hx("7BD389")):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    rrect(ctx, -90, -45, 180, 90, 10)
    fill_line(ctx, col, 5)
    ctx.arc(0, 0, 26, 0, 2 * math.pi)
    rgb(ctx, mix(col, INK, 0.2))
    ctx.fill()
    text(ctx, "$", 0, 14, 40, INK)
    ctx.restore()


def wallet_box(ctx, x, y, s, t, col=PURPLE, label=""):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -70, -50, 140, 100, 18)
    fill_line(ctx, col)
    rrect(ctx, 20, -20, 60, 40, 12)
    fill_line(ctx, mix(col, WHITE, 0.3), 4)
    ctx.arc(46, 0, 8, 0, 2 * math.pi)
    rgb(ctx, INK)
    ctx.fill()
    if label:
        text(ctx, label, 0, 90, 30, INK)
    ctx.restore()


def arrow(ctx, x0, y0, x1, y1, col=INK, w=10, head=26, a=1.0):
    ang = math.atan2(y1 - y0, x1 - x0)
    ctx.move_to(x0, y0)
    ctx.line_to(x1 - head * 0.6 * math.cos(ang), y1 - head * 0.6 * math.sin(ang))
    rgb(ctx, col, a)
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.move_to(x1, y1)
    ctx.line_to(x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45))
    ctx.line_to(x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))
    ctx.close_path()
    ctx.fill()


def laptop(ctx, x, y, s, t, screen=None, col=hx("B9C0D6")):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -300, -400, 600, 380, 24)
    fill_line(ctx, DARK)
    rrect(ctx, -276, -376, 552, 332, 10)
    rgb(ctx, WHITE)
    ctx.fill()
    ctx.save()
    rrect(ctx, -276, -376, 552, 332, 10)
    ctx.clip()
    ctx.translate(-276, -376)
    if screen:
        screen(ctx, 552, 332)
    ctx.restore()
    ctx.move_to(-360, -20)
    ctx.line_to(360, -20)
    ctx.line_to(330, 20)
    ctx.line_to(-330, 20)
    ctx.close_path()
    fill_line(ctx, col)
    ctx.restore()


def trade_screen(t, bal_fn, label="CRYPTOPRO+", rising=True, frozen=False, vip=0.0):
    """fake trading platform: balance, chart line, buttons"""
    def draw(ctx, w, h):
        rgb(ctx, hx("0F1630"))
        ctx.rectangle(0, 0, w, h)
        ctx.fill()
        text(ctx, label, 20, 40, 26, MINT, 1, "left")
        if vip > 0:
            k = pop(t, 0, 0.4) * vip
            ctx.save()
            ctx.translate(w - 70, 30)
            ctx.scale(k, k)
            rrect(ctx, -50, -20, 100, 40, 12)
            fill_line(ctx, GOLD, 3)
            text(ctx, "VIP", 0, 10, 24, INK)
            ctx.restore()
        bal = bal_fn(t)
        text(ctx, "BALANCE", 20, 80, 16, GREY, 1, "left", False)
        text(ctx, f"${bal:,.0f}", 20, 124, 44, WHITE, 1, "left")
        # chart
        ctx.move_to(20, h - 40)
        n = 40
        for i in range(n + 1):
            xx = 20 + i * (w - 40) / n
            base = (i / n) if rising else 0.5
            yy = h - 40 - (h - 190) * (0.15 + 0.75 * base) + 10 * math.sin(i * 1.7 + t * 2)
            ctx.line_to(xx, yy)
        rgb(ctx, MINT if not frozen else GREY)
        ctx.set_line_width(5)
        ctx.stroke()
        if frozen:
            ctx.rectangle(0, 0, w, h)
            rgb(ctx, hx("0F1630"), 0.55)
            ctx.fill()
            k = pop(t, 0.3, 0.4)
            ctx.save()
            ctx.translate(w / 2, h / 2)
            ctx.rotate(-0.12)
            ctx.scale(k, k)
            rrect(ctx, -190, -44, 380, 88, 14)
            fill_line(ctx, RED, 5)
            text(ctx, "ACCOUNT FROZEN", 0, 14, 38, WHITE)
            ctx.restore()
    return draw


def manual(ctx, x, y, s, t, pages=("DAY 1  Wrong number", "DAY 10  The uncle", "DAY 30  Special event"), hl=-1):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.05 + 0.01 * math.sin(t))
    ctx.scale(s, s)
    rrect(ctx, -300, -360, 600, 720, 16)
    fill_line(ctx, WHITE)
    text(ctx, "SCRIPT", 0, -290, 54, RED)
    for i, ln in enumerate(pages):
        yy = -190 + i * 140
        if i == hl:
            rrect(ctx, -270, yy - 50, 540, 80, 12)
            rgb(ctx, YELLOW, 0.8 + 0.2 * math.sin(t * 6))
            ctx.fill()
        text(ctx, ln, -250, yy, 34, INK, 1, "left")
        ctx.move_to(-250, yy + 30)
        ctx.line_to(200, yy + 30)
        rgb(ctx, GREY, 0.5)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()


def passport(ctx, x, y, s, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    rrect(ctx, -90, -130, 180, 260, 14)
    fill_line(ctx, hx("7A1E2E"))
    ctx.arc(0, -10, 44, 0, 2 * math.pi)
    rgb(ctx, GOLD)
    ctx.set_line_width(6)
    ctx.stroke()
    text(ctx, "PASSPORT", 0, 90, 26, GOLD)
    ctx.restore()


def phone_rack(ctx, x, y, cols, rows, t, seed=8, cell=58):
    rrect(ctx, x - 20, y - 20, cols * cell + 40, rows * cell * 1.6 + 40, 12)
    fill_line(ctx, hx("4A4766"))
    rnd = random.Random(seed)
    for i in range(cols):
        for j in range(rows):
            px, py = x + i * cell, y + j * cell * 1.6
            rrect(ctx, px, py, cell * 0.72, cell * 1.35, 7)
            on = 0.5 + 0.5 * math.sin(t * rnd.uniform(1.5, 6) + i * 1.3 + j)
            rgb(ctx, mix(hx("1E2A4A"), rnd.choice((MINT, PINK, SKY, YELLOW)), on))
            ctx.fill()


def stamp(ctx, x, y, s, t, t0, label, col=RED, ang=-12):
    k = pop(t, t0, 0.25)
    if k <= 1e-3:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(ang))
    sc = s * (2.2 - 1.2 * min(1, (t - t0) / 0.18))
    ctx.scale(sc, sc)
    w = text_w(ctx, label, 64) + 60
    rrect(ctx, -w / 2, -56, w, 112, 18)
    rgb(ctx, col)
    ctx.set_line_width(10)
    ctx.stroke()
    text(ctx, label, 0, 22, 64, col)
    ctx.restore()


def big_number(ctx, x, y, t, t0, value, fmt, size=150, col=INK, dur=1.2):
    u = eout((t - t0) / dur) if t > t0 else 0
    text(ctx, fmt(value * u), x, y, size, col, 1, "center", True, 14, WHITE)

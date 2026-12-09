"""Whyforia ep. 003 — every shot, keyed by the narrator line it sits on (and the piece of the line).

Same rules as ep. 002 (checked in ep003.check()): no shot over 5 s, every character has a mouth and never
stands still, anything that travels faces where it goes, no design used twice, nothing over faces,
no sources on screen. Visual plan: plans/ep003-visual.md.
"""
import math
import random

from engine import W, H, rgba, text, rrect, clamp, ease_in_out, ease_out, text_width
from kit02 import (INK, CREAM, WHITE, NIGHT, NIGHT2, DUSK, PLUM, AMBER, GOLD, CORAL, ROSE, MINT, TEAL, SKYB,
                   BLUE, SAND, GREY, PAPER, WOOD, WOOD2, BRICK, Char, walk, mini, label, big, count, chapter,
                   grad, glowc, stars, moon, night_sky, day_sky, skyline, room, sofa, cafe, steam, table, chair,
                   laptop, phone, face_icon, bubble, coin, bars, ring, spotlight, confetti, bokeh, stamp, card)
from kit27 import hexc, mix, line, circle, ellipse, fillstroke, outline, noise1, pop, cam, TAU

SHOTS = {}


def shot(lid, part=0):
    def deco(fn):
        SHOTS[(lid, part)] = fn
        return fn
    return deco


ZOE = Char("maya", seed=2, skin=hexc("F1C9A5"), body=hexc("2A9D8F"), hair=hexc("7A4528"), hair_style="pony")
LEO = Char("man", seed=3, skin=hexc("D9A77F"), body=hexc("E76F51"), hair=hexc("3B2416"), hair_style="side")
MGR = Char("woman", seed=9, skin=hexc("B07A55"), body=hexc("5C7AEA"), hair=hexc("1F1B2E"))
BOSS = Char("banker", seed=7, skin=hexc("EAC6A0"))
SEN = Char("man", seed=11, skin=hexc("EAC6A0"), body=hexc("34495E"), hair=hexc("B8B8C4"))
ZOE_S = Char("maya", seed=2, skin=hexc("F1C9A5"), body=hexc("2A9D8F"), hair=hexc("7A4528"), hair_style="pony", scale=0.7)
LEO_S = Char("man", seed=3, skin=hexc("D9A77F"), body=hexc("E76F51"), hair=hexc("3B2416"), hair_style="side", scale=0.7)
OFFICE = hexc("1E2247")
OFFICE2 = hexc("2E2A5C")
SCREEN = hexc("BFE3FF")
RED = CORAL


def k_(t, a, dur=0.5):
    return ease_out(clamp((t - a) / dur))


# ======================================================================== props
def bot(ctx, t, x, y, s=1.0, look=(0, 0), angry=False, facing=1, arm=0.0, talk=0.0, a=1.0):
    """The AI gatekeeper (same design as the thumbnail): monitor head, two mint eyes, small body.
    It always moves: hover bob, antenna blink, eyes that blink."""
    bobv = 6 * math.sin(t * 2.2 + x * 0.01)
    ctx.save()
    ctx.translate(x, y + bobv)
    ctx.scale(s * facing, s)
    glowc(ctx, 0, -120, 260, MINT, 0.3 * a)
    rrect(ctx, -70, 0, 140, 170, 30)
    fillstroke(ctx, hexc("3A3F5C"), 8, a)
    sw = 0.25 * math.sin(t * 3)
    line(ctx, [(-70, 40), (-130 - 20 * arm, 110 - 120 * arm + 10 * sw)], 18, INK)
    line(ctx, [(70, 40), (130 + 40 * arm, 110 - 140 * arm - 10 * sw)], 18, INK)
    rrect(ctx, -150, -230, 300, 220, 36)
    fillstroke(ctx, hexc("2B2F45"), 9, a)
    rrect(ctx, -122, -204, 244, 168, 24)
    rgba(ctx, hexc("0E2A2A"), a)
    ctx.fill()
    blink = 0.15 if (t * 0.7 + x * 0.003) % 3.1 < 0.12 else 1.0
    for ex in (-55, 55):
        ctx.new_path()
        ctx.save()
        ctx.translate(ex + look[0] * 10, -125 + look[1] * 8)
        ctx.scale(1, (1.25 if not angry else 0.6) * blink)
        ctx.arc(0, 0, 24, 0, TAU)
        ctx.restore()
        rgba(ctx, MINT, a)
        ctx.fill()
    if angry:
        line(ctx, [(-85, -160), (-25, -145)], 9, MINT)
        line(ctx, [(85, -160), (25, -145)], 9, MINT)
    if talk > 0:
        o = 4 + 10 * abs(math.sin(t * 11)) * talk
        rrect(ctx, -30, -78 - o / 2, 60, o, o / 2)
        rgba(ctx, MINT, a)
        ctx.fill()
    else:
        line(ctx, [(-26, -72), (26, -72)], 6, MINT)
    line(ctx, [(0, -230), (0, -275)], 8, INK)
    circle(ctx, 0, -285, 14)
    fillstroke(ctx, CORAL if (t * 2) % 1 < 0.6 else hexc("7A2E2E"), 5, a)
    ctx.restore()


def desk(ctx, x, y, w=520, col=hexc("8A5632")):
    rrect(ctx, x - w / 2, y, w, 30, 8)
    fillstroke(ctx, col, 7)
    line(ctx, [(x - w / 2 + 30, y + 30), (x - w / 2 + 30, y + 240)], 14, INK)
    line(ctx, [(x + w / 2 - 30, y + 30), (x + w / 2 - 30, y + 240)], 14, INK)


def paper(ctx, x, y, w=300, h=400, rot=0.0, lines_n=7, col=WHITE, a=1.0, title=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    rrect(ctx, -w / 2, -h / 2, w, h, 14)
    fillstroke(ctx, col, 8, a)
    y0 = -h / 2 + 60
    if title:
        text(ctx, title, 0, -h / 2 + 64, INK, a=a, align="center", face="Bebas Neue", size=int(w * 0.18), bold=False)
        y0 += 50
    for k in range(lines_n):
        yy = y0 + k * (h - (y0 + h / 2) - 30) / max(lines_n, 1)
        line(ctx, [(-w / 2 + 40, yy), (w / 2 - 40 - (k % 3) * w * 0.13, yy)], 9, hexc("B9B4C8"))
    ctx.restore()


def envelope(ctx, x, y, s=1.0, rot=0.0, col=WHITE, a=1.0, seal=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -90, -58, 180, 116, 10)
    fillstroke(ctx, col, 6, a)
    ctx.new_path()
    ctx.move_to(-88, -54)
    ctx.line_to(0, 10)
    ctx.line_to(88, -54)
    outline(ctx, 6, a)
    ctx.stroke()
    if seal:
        circle(ctx, 0, 10, 16)
        fillstroke(ctx, seal, 4, a)
    ctx.restore()


def red_stamp(ctx, t, s, x, y, at, size=110, rot=-0.22, col=RED):
    if t < at:
        return
    k = pop(t, at, 0.35)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(1.6 - 0.6 * k, 1.6 - 0.6 * k)
    w = text_width(ctx, s, face="Bebas Neue", size=size, bold=False) + 60
    rrect(ctx, -w / 2, -size * 0.55, w, size * 1.0, 16)
    ctx.set_line_width(12)
    rgba(ctx, col, min(1.0, k))
    ctx.stroke()
    text(ctx, s, 0, size * 0.36, col, a=min(1.0, k), align="center", face="Bebas Neue", size=size, bold=False)
    ctx.restore()


def clock_card(ctx, s, x, y, col=AMBER, w=430):
    card(ctx, x, y, w, 120, INK, 26)
    label(ctx, s, x, y + 24, 76, col, face="Bebas Neue", bold=False, shadow=False)


def night_room(ctx, t, wall=OFFICE2, lamp=True):
    room(ctx, t, wall=wall, floor=hexc("3A2E4A"), wx=1440, lamp=1580 if lamp else None, poster=[TEAL, AMBER])


def ladder(ctx, x, y0, y1, w=240, rungs=9, gone=0, col=hexc("8A5632"), fade=0.0, labels=None, lw=20):
    """Vertical ladder; `gone` bottom rungs missing (broken stubs); `fade` 0..1 fades the next one out."""
    line(ctx, [(x - w / 2, y0), (x - w / 2, y1)], lw + 4, col)
    line(ctx, [(x + w / 2, y0), (x + w / 2, y1)], lw + 4, col)
    gap = (y1 - y0) / (rungs + 0.5)
    for k in range(rungs):
        yy = y1 - gap * (k + 0.7)
        if k < gone:
            line(ctx, [(x - w / 2, yy), (x - w / 2 + 30, yy + 8)], lw - 4, col)
            line(ctx, [(x + w / 2, yy), (x + w / 2 - 30, yy - 6)], lw - 4, col)
            continue
        a = 1.0 - fade if k == gone else 1.0
        ctx.new_path()
        ctx.move_to(x - w / 2, yy)
        ctx.line_to(x + w / 2, yy)
        ctx.set_line_width(lw + 8)
        rgba(ctx, INK, a)
        ctx.stroke()
        ctx.move_to(x - w / 2, yy)
        ctx.line_to(x + w / 2, yy)
        ctx.set_line_width(lw)
        rgba(ctx, col, a)
        ctx.stroke()
        if labels and k < len(labels) and labels[k]:
            label(ctx, labels[k], x + w / 2 + 30, yy + 14, 40, WHITE, align="left", a=a)


def door(ctx, x, y, w=260, h=440, open_k=0.0, col=hexc("8A5632"), sign=None, sign_col=MINT):
    """A door in a wall, feet at y. open_k 0 closed .. 1 open (swings inward, light spills)."""
    rrect(ctx, x - w / 2 - 20, y - h - 20, w + 40, h + 20, 10)
    fillstroke(ctx, hexc("2B2440"), 8)
    if open_k > 0:
        ctx.rectangle(x - w / 2, y - h, w, h)
        rgba(ctx, hexc("FFE6A8"))
        ctx.fill()
        glowc(ctx, x, y - h / 2, w * 1.3, GOLD, 0.35 * open_k)
    dw = w * (1 - 0.82 * open_k)
    rrect(ctx, x - w / 2, y - h, dw, h, 8)
    fillstroke(ctx, col, 8)
    circle(ctx, x - w / 2 + dw - 30, y - h / 2, 12)
    fillstroke(ctx, GOLD, 5)
    if sign:
        card(ctx, x, y - h - 70, w + 40, 80, INK, 16)
        label(ctx, sign, x, y - h - 52, 48, sign_col, face="Bebas Neue", bold=False, shadow=False)


def counter(ctx, s, x, y, col=WHITE, size=60, bg=INK, w=None):
    w = w or text_width(ctx, s, face="Bebas Neue", size=size, bold=False) + 60
    card(ctx, x, y, w, size * 1.4, bg, 20)
    label(ctx, s, x, y + size * 0.36, size, col, face="Bebas Neue", bold=False, shadow=False)


def zoe_desk(ctx, t, x=960, y=880, s=1.0, mouth="flat", action="type", brow=None, look=(1, 0.2), glow=SKYB,
             screen=SKYB, fear=0.0, talk=0.0):
    desk(ctx, x + 180 * s, y - 230 * s, 520 * s)
    laptop(ctx, t, x + 230 * s, y - 232 * s, 1.1 * s, facing=-1, screen=screen)
    glowc(ctx, x + 140 * s, y - 420 * s, 260 * s, glow, 0.25)
    chair(ctx, x - 40 * s, y, 1)
    ZOE.draw(ctx, t, x - 10 * s, y, 1, action, look=look, mouth=mouth, brow=brow, glow=glow, seat=True, fear=fear,
             talk=talk)


# ======================================================================== A  cold open
@shot("a1")
def a1(ctx, t, d):
    with cam(ctx, t, d, 1.0, 1.18, (960, 560), (900, 600)):
        night_sky(ctx, t)
        stars(ctx, t, 50, 3)
        moon(ctx, t, 1640, 170, 60)
        skyline(ctx, t, 760, 7, lit=0.25, hi=[(3, 2, 1, SKYB)])
        ctx.rectangle(-200, 760, W + 400, 400)
        rgba(ctx, mix(NIGHT, INK, 0.5))
        ctx.fill()
    clock_card(ctx, "11:42 PM", 340, 140)


@shot("a1", 1)
def a1b(ctx, t, d):
    with cam(ctx, t, d, 1.08, 1.18, (960, 560), (1000, 520)):
        night_room(ctx, t)
        zoe_desk(ctx, t, 760, 900, 1.0, mouth="flat", action="type", look=(1, 0.3))
    n = int(count(t, 0.2, d * 0.6, 109, 112))
    counter(ctx, f"APPLICATION #{n}", 1440, 210, WHITE, 64, CORAL)
    label(ctx, "ZOE, 22", 400, 980, 84, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@shot("a2")
def a2(ctx, t, d):
    # the inbox ping: the clock flips 11:42 -> 11:43, a mail slides in
    grad(ctx, hexc("1B1F3B"), hexc("10122A"))
    with cam(ctx, t, d, 1.0, 1.08, (960, 540), (960, 520)):
        rrect(ctx, 360, 160, 1200, 760, 40)
        fillstroke(ctx, hexc("2B2F45"), 12)
        rrect(ctx, 400, 200, 1120, 680, 26)
        rgba(ctx, SCREEN)
        ctx.fill()
        rrect(ctx, 400, 200, 1120, 90, 26)
        rgba(ctx, hexc("8FB7E8"))
        ctx.fill()
        text(ctx, "INBOX", 450, 264, INK, face="Bebas Neue", size=56, bold=False)
        flip = t > d * 0.35
        clock_card(ctx, "11:43 PM" if flip else "11:42 PM", 1300, 230, CORAL if flip else AMBER, 330)
        k = k_(t, d * 0.4, 0.45)
        for j in range(4):
            yy = 340 + j * 130 + (130 * k if j > 0 else 0)
            if j == 0:
                if k <= 0:
                    continue
                ctx.save()
                ctx.translate(0, -60 * (1 - k))
                rrect(ctx, 440, 330, 1040, 110, 18)
                fillstroke(ctx, WHITE, 6, k)
                circle(ctx, 500, 385, 26)
                fillstroke(ctx, CORAL, 5, k)
                text(ctx, "Re: Your application", 550, 380, INK, a=k, face="Fredoka", size=40)
                text(ctx, "We regret to inform you...", 550, 422, GREY, a=k, face="Fredoka", size=30, bold=False)
                ctx.restore()
                continue
            rrect(ctx, 440, yy, 1040, 110, 18)
            fillstroke(ctx, hexc("E6EEF8"), 5)
            line(ctx, [(500, yy + 45), (900 - j * 60, yy + 45)], 12, hexc("B9C6D8"))
            line(ctx, [(500, yy + 78), (1100 - j * 90, yy + 78)], 9, hexc("CBD6E4"))
    if t > d * 0.4:
        a = 1 - clamp((t - d * 0.4) / 0.8)
        circle(ctx, 1480, 360, 40 + 80 * (1 - a))
        ctx.set_line_width(6)
        rgba(ctx, CORAL, a)
        ctx.stroke()


@shot("a3")
def a3(ctx, t, d):
    # the thumbnail scene: Zoe, the robot, the stamp
    grad(ctx, hexc("2E2A5C"), hexc("14122A"))
    glowc(ctx, 1450, 420, 600, MINT, 0.22)
    with cam(ctx, t, d, 1.06, 1.0, (960, 540), (960, 560)):
        bot(ctx, t, 1460, 640, 1.3, look=(-1, 0.4), angry=True, facing=1, arm=k_(t, d * 0.3, 0.3) * 0.6)
        paper(ctx, 1060, 650, 300, 400, -0.08 + 0.02 * math.sin(t), title="ZOE")
        red_stamp(ctx, t, "REJECTED", 1060, 640, d * 0.35, 110)
        ZOE.draw(ctx, t, 470, 1100, 1, "idle", look=(1, -0.1), mouth="open" if t > d * 0.35 else "flat",
                 brow="sad" if t > d * 0.35 else None, fear=0.9 * k_(t, d * 0.35))
    if t > d * 0.5:
        label(ctx, "no human read it", 960, 1010, 54, WHITE, a=k_(t, d * 0.5))


@shot("a3b")
def a3b(ctx, t, d):
    # 40 minutes vs less than one: two clocks
    grad(ctx, hexc("1E2247"), hexc("141734"))
    for side, (cx, lab, col, mins) in enumerate(((560, "ZOE", AMBER, 40), (1360, "THE ROBOT", MINT, 0.8))):
        circle(ctx, cx, 470, 230)
        fillstroke(ctx, CREAM, 12)
        frac = clamp(t / max(d * 0.8, 0.1)) * mins / 60
        ctx.new_path()
        ctx.move_to(cx, 470)
        ctx.arc(cx, 470, 200, -math.pi / 2, -math.pi / 2 + TAU * frac)
        ctx.close_path()
        rgba(ctx, col, 0.8)
        ctx.fill()
        for k in range(12):
            an = k * TAU / 12
            line(ctx, [(cx + 185 * math.cos(an), 470 + 185 * math.sin(an)), (cx + 210 * math.cos(an), 470 + 210 * math.sin(an))], 7, INK)
        an = -math.pi / 2 + TAU * frac
        line(ctx, [(cx, 470), (cx + 170 * math.cos(an), 470 + 170 * math.sin(an))], 12, INK)
        circle(ctx, cx, 470, 16)
        fillstroke(ctx, INK, 4)
        label(ctx, lab, cx, 800, 72, col, face="Bebas Neue", bold=False)
        label(ctx, "40 MINUTES" if side == 0 else "UNDER 1 MINUTE", cx, 880, 56, WHITE, face="Bebas Neue", bold=False,
              a=k_(t, 0.4 + side * 0.5))
    ZOE_S.draw(ctx, t, 240, 1060, 1, "type", look=(1, 0), mouth="flat", seat=False)
    bot(ctx, t, 1700, 900, 0.5, look=(-1, 0))


@shot("a4")
def a4(ctx, t, d):
    bokeh(ctx, t, hexc("3A2E5C"), hexc("7A4E8C"), 4)
    for j, (s, y, rot, at) in enumerate((("GEN Z IS LAZY", 380, -0.04, 0.3), ("THEY DON'T WANT TO WORK", 650, 0.035, 0.62))):
        k = k_(t, d * at, 0.4)
        x = 960 + (1 if j else -1) * 1400 * (1 - k)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(rot + 0.01 * math.sin(t + j))
        card(ctx, 0, 0, 980, 170, PAPER, 18)
        rrect(ctx, -466, -62, 100, 28, 8)
        rgba(ctx, CORAL)
        ctx.fill()
        text(ctx, "OPINION", -456, -41, WHITE, face="Bebas Neue", size=26, bold=False)
        text(ctx, s, 0, 40, INK, align="center", face="Bebas Neue", size=86, bold=False)
        ctx.restore()
    BOSS.draw(ctx, t, 1700, 1080, -1, "point", look=(-1, -0.4), mouth="talk", talk=1.0, brow="down")


@shot("a5")
def a5(ctx, t, d):
    # the headline cracks under a rising bar
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    h = 560 * k_(t, 0.3, d * 0.6)
    rrect(ctx, 840, 920 - h, 240, h, 18)
    fillstroke(ctx, MINT, 8)
    label(ctx, "APPLICATIONS", 960, 990, 60, WHITE, face="Bebas Neue", bold=False)
    crack = clamp((h - 300) / 200)
    ctx.save()
    ctx.translate(960, 300)
    ctx.rotate(-0.04)
    for side in (-1, 1):
        ctx.save()
        ctx.translate(side * 60 * crack, -30 * crack)
        ctx.rotate(side * 0.18 * crack)
        ctx.rectangle(-490 if side < 0 else 0, -90, 490, 180)
        ctx.clip()
        card(ctx, 0, 0, 980, 170, PAPER, 18, 1 - 0.4 * crack)
        text(ctx, "GEN Z IS LAZY", 0, 40, INK, align="center", face="Bebas Neue", size=86, bold=False, a=1 - 0.4 * crack)
        ctx.restore()
    ctx.restore()
    cheer = crack > 0.5
    for j, ch in enumerate((ZOE_S, LEO_S, ZOE_S)):
        ch.draw(ctx, t + j, 300 + j * 150, 1060, 1, "cheer" if cheer else "type", look=(1, -0.5),
                mouth="grin" if cheer else "flat")


@shot("a6")
def a6(ctx, t, d):
    # two piles of envelopes: three years ago vs now (one pile doubles)
    grad(ctx, hexc("FFE9C7"), hexc("FFD9A8"))
    ctx.rectangle(0, 860, W, 220)
    rgba(ctx, hexc("E0A866"))
    ctx.fill()
    n2 = int(count(t, 0.4, d * 0.6, 6, 12))
    for side, (cx, n, lab) in enumerate(((620, 6, "3 YEARS AGO"), (1300, n2, "NOW"))):
        for k in range(n):
            envelope(ctx, cx + 14 * math.sin(k * 1.7), 820 - k * 52, 1.2, 0.08 * math.sin(k * 2.3), WHITE)
        label(ctx, lab, cx, 960, 66, INK, face="Bebas Neue", bold=False, shadow=False)
    label(ctx, "x2", 1560, 400, 150, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.7))
    LEO_S.draw(ctx, t, 1700, 900, -1, "hold", look=(-1, -0.2), mouth="oh", brow="up")


@shot("a7")
def a7(ctx, t, d):
    # zoom down the ladder to its foot: something is wrong down there
    with cam(ctx, t, d, 1.0, 1.6, (960, 540), (960, 860)):
        day_sky(ctx, t)
        ctx.rectangle(-200, 940, W + 400, 300)
        rgba(ctx, hexc("7FB685"))
        ctx.fill()
        ladder(ctx, 960, -200, 940, 260, 12, 0)
        for k in range(4):
            mini(ctx, 960 + (k - 1.5) * 70, 260 - k * 150, 0.8, BLUE, t=t, seed=k)
    if t > d * 0.55:
        label(ctx, "?", 1220, 700, 200, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.55))


@shot("a8")
def a8(ctx, t, d):
    # the first rung fades out under a waiting graduate
    day_sky(ctx, t, top=hexc("A6D8F5"), bot=hexc("FFEFD6"))
    ctx.rectangle(0, 940, W, 140)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    ladder(ctx, 1080, 60, 940, 280, 8, 0, fade=clamp((t - d * 0.3) / (d * 0.5)),
           labels=["the job where you learn the job"])
    ZOE.draw(ctx, t, 640, 950, 1, "reach", look=(1, -0.4), mouth="oh" if t > d * 0.5 else "flat", brow="up")


@shot("a9")
def a9(ctx, t, d):
    # the map of the episode: three cards
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    items = (("WHO TOOK IT", MINT), ("WHO READS YOU NOW", AMBER), ("WHAT NOBODY SAYS", CORAL))
    for j, (s, col) in enumerate(items):
        k = k_(t, 0.2 + j * d * 0.25, 0.4)
        x = 360 + j * 600
        ctx.save()
        ctx.translate(x, 560 + 30 * (1 - k) + 6 * math.sin(t * 2 + j))
        card(ctx, 0, 0, 500, 420, INK, 30, k)
        text(ctx, str(j + 1), 0, -40, col, a=k, align="center", face="Bebas Neue", size=200, bold=False)
        text(ctx, s, 0, 130, WHITE, a=k, align="center", face="Bebas Neue", size=54, bold=False)
        ctx.restore()
    label(ctx, "THE NEXT 10 MINUTES", 960, 180, 80, WHITE, face="Bebas Neue", bold=False)


@shot("a10")
def a10(ctx, t, d):
    # a half-lit iceberg: the visible half is AI, the dark half under the water
    grad(ctx, hexc("1B2A4A"), hexc("0E1A30"))
    ctx.rectangle(0, 520, W, 560)
    rgba(ctx, hexc("12325A"))
    ctx.fill()
    yb = 6 * math.sin(t * 1.4)
    ctx.new_path()
    ctx.move_to(760, 520 + yb)
    ctx.line_to(900, 260 + yb)
    ctx.line_to(1000, 330 + yb)
    ctx.line_to(1100, 220 + yb)
    ctx.line_to(1200, 520 + yb)
    ctx.close_path()
    fillstroke(ctx, WHITE, 8)
    ctx.new_path()
    ctx.move_to(760, 520 + yb)
    ctx.line_to(620, 760 + yb)
    ctx.line_to(820, 980 + yb)
    ctx.line_to(1160, 1010 + yb)
    ctx.line_to(1380, 780 + yb)
    ctx.line_to(1200, 520 + yb)
    ctx.close_path()
    fillstroke(ctx, hexc("3D6A9A"), 8, 0.85)
    label(ctx, "AI", 990, 470, 90, INK, face="Bebas Neue", bold=False, shadow=False)
    label(ctx, "?", 1000, 830, 200, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.5))
    for k in range(3):
        x = (t * 60 + k * 700) % (W + 400) - 200
        line(ctx, [(x, 530 + k * 6), (x + 160, 530 + k * 6)], 5, hexc("7FB0E0"))


# ======================================================================== B  the first rung
@shot("b1")
def b1(ctx, t, d):
    with cam(ctx, t, d, 1.05, 1.0, (960, 540), (960, 540)):
        hexoffice = hexc("FFF0D6")
        grad(ctx, hexoffice, hexc("F4D9B0"))
        ctx.rectangle(0, 880, W, 200)
        rgba(ctx, WOOD2)
        ctx.fill()
        desk(ctx, 1300, 660, 600)
        BOSS.draw(ctx, t, 1560, 880, -1, "talk", look=(-1, 0), mouth="talk", talk=0.8)
        walk(LEO, ctx, t, d, 640, 980, 885, mouth="grin")
        paper(ctx, 1200, 620, 120, 150, -0.1, 3)
    chapter(ctx, t, d, 1, "THE FIRST RUNG", MINT)


@shot("b2")
def b2(ctx, t, d):
    # four boring tasks, one after the other, ticking
    grad(ctx, hexc("F8E7C8"), hexc("EFD3A8"))
    tasks = ("COPY THE DATA", "WRITE THE FIRST DRAFT", "FIX THE SMALL BUG", "ANSWER THE EASY TICKET")
    for j, s in enumerate(tasks):
        k = k_(t, j * d * 0.2, 0.35)
        y = 220 + j * 190
        card(ctx, 760, y, 900, 140, WHITE, 22, k)
        text(ctx, s, 380, y + 22, INK, a=k, face="Bebas Neue", size=66, bold=False)
        rrect(ctx, 1140, y - 30, 60, 60, 12)
        fillstroke(ctx, WHITE, 6, k)
        if t > j * d * 0.2 + 0.4:
            line(ctx, [(1152, y), (1168, y + 18), (1192, y - 20)], 9, MINT)
    LEO.draw(ctx, t, 1560, 1000, -1, "type", look=(-1, 0.3), mouth="flat", seat=False)
    desk(ctx, 1410, 790, 300)
    laptop(ctx, t, 1400, 790, 0.8, facing=1)


@shot("b3")
def b3(ctx, t, d):
    # slow and cheap: a snail-shaped progress bar and a tiny piggy price tag
    grad(ctx, hexc("FFF6E5"), hexc("FFE4C2"))
    rrect(ctx, 360, 150, 1200, 90, 45)
    fillstroke(ctx, WHITE, 8)
    p = 0.15 + 0.5 * clamp(t / d)
    rrect(ctx, 370, 160, 1180 * p, 70, 35)
    rgba(ctx, MINT)
    ctx.fill()
    label(ctx, "LEARNING...", 960, 120, 64, INK, face="Bebas Neue", bold=False, shadow=False)
    card(ctx, 1460, 680, 300, 140, GOLD, 22, 1, rot=0.12 * math.sin(t * 2))
    label(ctx, "$ CHEAP", 1460, 705, 70, INK, face="Bebas Neue", bold=False, shadow=False)
    LEO.draw(ctx, t, 620, 1020, 1, "think", look=(1, -0.4), mouth="smirk")
    BOSS.draw(ctx, t, 1060, 1020, -1, "shrug", look=(-1, 0), mouth="smile")


@shot("b4")
def b4(ctx, t, d):
    # the robot does all four tasks at once, sparks of speed
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    bot(ctx, t * 2.5, 960, 720, 1.2, look=(0, 0.3), arm=0.5 + 0.5 * math.sin(t * 14))
    for j in range(4):
        an = t * 3 + j * TAU / 4
        x, y = 960 + 520 * math.cos(an), 520 + 220 * math.sin(an)
        paper(ctx, x, y, 140, 180, 0.3 * math.sin(an), 4)
        if (t * 3 + j) % 1 < 0.5:
            line(ctx, [(x + 30, y), (x + 50, y + 20), (x + 80, y - 30)], 10, MINT)
    label(ctx, "SECONDS", 960, 1010, 80, MINT, face="Bebas Neue", bold=False)


@shot("b4b")
def b4b(ctx, t, d):
    # price tags: a beginner's slow first try vs a near-free AI pass
    grad(ctx, hexc("F8E7C8"), hexc("EFD3A8"))
    LEO_S.draw(ctx, t, 520, 900, 1, "type", look=(1, 0.2), mouth="grit", brow="down")
    desk(ctx, 690, 690, 300)
    paper(ctx, 690, 600, 120, 150, 0.06, 4)
    bot(ctx, t, 1380, 820, 0.8, look=(-1, 0))
    for j, (x, s, col) in enumerate(((560, "SLOW", AMBER), (1380, "ALMOST FREE", MINT))):
        k = k_(t, 0.3 + j * d * 0.35, 0.4)
        card(ctx, x, 260, 420, 130, col, 26, k, rot=-0.05 + 0.1 * j)
        text(ctx, s, x, 290, INK, a=k, align="center", face="Bebas Neue", size=74, bold=False)


@shot("b5")
def b5(ctx, t, d):
    # a river of paychecks flowing past a magnifying glass
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    for k in range(26):
        x = (t * 240 + k * 110) % (W + 300) - 150
        y = 560 + 120 * math.sin(k * 1.3 + x * 0.004)
        card(ctx, x, y, 140, 70, WHITE, 10, 1, lw=5, rot=0.1 * math.sin(k))
        text(ctx, "$", x - 40, y + 18, MINT, face="Bebas Neue", size=48, bold=False)
    mx = 960 + 160 * math.sin(t * 0.8)
    circle(ctx, mx, 520, 170)
    ctx.set_line_width(22)
    rgba(ctx, INK)
    ctx.stroke()
    line(ctx, [(mx + 120, 640), (mx + 240, 800)], 34, INK)
    label(ctx, "MILLIONS OF PAYCHECKS", 960, 180, 78, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("b6")
def b6(ctx, t, d):
    # sorting jobs: two bins, coders and a support headset drop on the left
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    rrect(ctx, 240, 560, 620, 420, 30)
    fillstroke(ctx, hexc("3A3F5C"), 9)
    label(ctx, "AI CAN DO IT", 550, 650, 64, MINT, face="Bebas Neue", bold=False)
    rrect(ctx, 1060, 560, 620, 420, 30)
    fillstroke(ctx, hexc("5A4A3A"), 9)
    label(ctx, "AI CAN'T", 1370, 650, 64, GOLD, face="Bebas Neue", bold=False)
    for j, (x0, s) in enumerate(((420, "</>"), (680, "HEADSET"))):
        y = min(820, 120 + 700 * clamp((t - j * 0.5) / 1.2))
        card(ctx, x0, y, 220, 110, WHITE, 18)
        text(ctx, s, x0, y + 20, INK, align="center", face="Bebas Neue", size=56, bold=False)
    bot(ctx, t, 960, 360, 0.55, look=(-1, 0.5))


@shot("b7")
def b7(ctx, t, d):
    # the hands-on jobs: nurse, electrician, cook — waving from the right bin
    day_sky(ctx, t)
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    looks = ((Char("scientist", seed=21, skin=hexc("8A5A3C")), "NURSE"),
             (Char("man", seed=22, skin=hexc("EAC6A0"), body=GOLD, hair=hexc("2A2A33")), "ELECTRICIAN"),
             (Char("barista", seed=23, skin=hexc("D9A77F")), "COOK"))
    for j, (ch, s) in enumerate(looks):
        x = 480 + j * 480
        ch.L["h"] = 0.8
        ch.draw(ctx, t + j, x, 980, 1 if j < 2 else -1, "wave" if j == 1 else "idle", look=(0, -0.2), mouth="grin")
        counter(ctx, s, x, 120 + 8 * math.sin(t * 2 + j), INK, 52, GOLD)


@shot("b8")
def b8(ctx, t, d):
    # young workers in AI-heavy jobs: a row of minis, some fading
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    gone = int(count(t, 0.4, d * 0.6, 0, 3))
    for k in range(25):
        x, y = 420 + (k % 9) * 135, 420 + (k // 9) * 230
        mini(ctx, x, y + 80, 1.0, SKYB, on=k < 25 - gone * 1 and not (k % 9 == 8 and gone > (k // 9)), t=t, seed=k)
    big(ctx, t, "-11%", 960, 250, 200, CORAL, at=d * 0.5)
    label(ctx, "AI-HEAVY JOBS · AGES 22-25", 960, 1010, 56, WHITE, face="Bebas Neue", bold=False)


@shot("b9")
def b9(ctx, t, d):
    # the hands-on side: a row growing
    day_sky(ctx, t, top=hexc("BFE6C9"), bot=hexc("FFF0D6"))
    n = int(count(t, 0.3, d * 0.6, 22, 25))
    for k in range(n):
        x, y = 420 + (k % 9) * 135, 420 + (k // 9) * 230
        mini(ctx, x, y + 80, 1.0, GOLD, t=t, seed=k, mouth=1)
    big(ctx, t, "+10%", 960, 250, 200, MINT, at=d * 0.5)
    label(ctx, "JOBS AI CAN'T TOUCH", 960, 1010, 56, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("b10")
def b10(ctx, t, d):
    # two runners: one track has a gap of 19%
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    for j, (y, col) in enumerate(((420, GOLD), (720, SKYB))):
        rrect(ctx, 200, y, 1520, 120, 30)
        fillstroke(ctx, hexc("3A3560"), 8)
        p = (0.85 if j == 0 else 0.66) * k_(t, 0.2, d * 0.6)
        rrect(ctx, 210, y + 10, 1500 * p, 100, 26)
        rgba(ctx, col)
        ctx.fill()
    label(ctx, "PEERS", 300, 395, 48, GOLD, face="Bebas Neue", bold=False, align="left")
    label(ctx, "22-25, AI-HEAVY JOBS", 300, 695, 48, SKYB, face="Bebas Neue", bold=False, align="left")
    big(ctx, t, "-19%", 1500, 690, 150, CORAL, at=d * 0.7)


@shot("b11")
def b11(ctx, t, d):
    # the older workers: relaxed at their desks with coffee
    with cam(ctx, t, d, 1.0, 1.1, (960, 560), (960, 540)):
        grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
        ctx.rectangle(0, 900, W, 180)
        rgba(ctx, WOOD2)
        ctx.fill()
        for j, x in enumerate((560, 1360)):
            desk(ctx, x + 120, 680, 420)
            laptop(ctx, t, x + 150, 680, 0.9, facing=-1)
            (SEN if j == 0 else BOSS).draw(ctx, t + j, x - 60, 900, 1, "hold", look=(1, -0.1), mouth="smile",
                                           prop="cup", seat=True)
            steam(ctx, t + j, x + 10, 560)
    label(ctx, "MOSTLY FINE", 960, 180, 90, MINT, face="Bebas Neue", bold=False)


@shot("b12")
def b12(ctx, t, d):
    # nobody pushed out: an office door with no one thrown through it
    grad(ctx, hexc("3A3560"), hexc("26233A"))
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, hexc("2B2440"))
    ctx.fill()
    door(ctx, 960, 880, 280, 470, 0.0, sign="EXIT")
    SEN.draw(ctx, t, 1360, 880, -1, "shrug", look=(-1, 0), mouth="smile")
    label(ctx, "FIRED?", 520, 360, 110, WHITE, face="Bebas Neue", bold=False)
    if t > d * 0.4:
        line(ctx, [(380, 300), (680, 400)], 16, CORAL)
        line(ctx, [(380, 400), (680, 300)], 16, CORAL)


@shot("b13")
def b13(ctx, t, d):
    # NOW HIRING flips to blank; a line of young people waiting outside
    grad(ctx, hexc("2E3A5C"), hexc("1E2247"))
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, hexc("3A3560"))
    ctx.fill()
    flip = clamp((t - d * 0.35) / 0.4)
    door(ctx, 1460, 880, 260, 460, 0.0)
    ctx.save()
    ctx.translate(1460, 300)
    ctx.scale(1, abs(1 - 2 * flip) + 0.02)
    card(ctx, 0, 0, 380, 110, MINT if flip < 0.5 else GREY, 18)
    if flip < 0.5:
        text(ctx, "NOW HIRING", 0, 26, INK, align="center", face="Bebas Neue", size=70, bold=False)
    ctx.restore()
    for j, ch in enumerate((ZOE_S, LEO_S, ZOE_S)):
        ch.draw(ctx, t + j * 0.7, 360 + j * 230, 900, 1, "idle", look=(1, -0.2),
                mouth="flat" if flip < 0.5 else "sad", brow="sad" if flip > 0.5 else None)


@shot("b14")
def b14(ctx, t, d):
    # the door doesn't open; a robot's eye glows in the frosted glass
    grad(ctx, hexc("1E2247"), hexc("101330"))
    with cam(ctx, t, d, 1.0, 1.15, (960, 560), (960, 520)):
        ctx.rectangle(-200, 880, W + 400, 300)
        rgba(ctx, hexc("2B2440"))
        ctx.fill()
        door(ctx, 960, 880, 300, 520, 0.0)
        rrect(ctx, 860, 430, 200, 160, 14)
        rgba(ctx, hexc("2A4A5A"))
        ctx.fill()
        if t > d * 0.55:
            a = k_(t, d * 0.55, 0.6)
            for ex in (920, 1000):
                circle(ctx, ex, 510, 18)
                rgba(ctx, MINT, a)
                ctx.fill()
            glowc(ctx, 960, 510, 150, MINT, 0.4 * a)
        ZOE.draw(ctx, t, 560, 885, 1, "reach", look=(1, -0.1), mouth="flat" if t < d * 0.55 else "oh", brow="up")


@shot("b15")
def b15(ctx, t, d):
    # not just tech: a map of the country made of tiny job icons
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    rnd = random.Random(15)
    k = k_(t, 0.1, d * 0.7)
    for i in range(140):
        x = 300 + rnd.random() * 1320
        y = 260 + rnd.random() * 560
        if ((x - 960) / 700) ** 2 + ((y - 540) / 320) ** 2 > 1:
            continue
        if i / 140 > k:
            continue
        circle(ctx, x, y, 12)
        fillstroke(ctx, (MINT, AMBER, SKYB, CORAL)[i % 4], 3)
    label(ctx, "EVERY JOB IN AMERICA", 960, 170, 80, INK, face="Bebas Neue", bold=False, shadow=False)
    label(ctx, "AND THE TASKS INSIDE IT", 960, 950, 56, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.5))


@shot("b16")
def b16(ctx, t, d):
    # a wage pie with a 12% slice glowing mint
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    cx, cy, r = 820, 560, 300
    circle(ctx, cx, cy, r)
    fillstroke(ctx, hexc("3A3F5C"), 10)
    fr = 0.12 * k_(t, 0.3, d * 0.5)
    ctx.new_path()
    ctx.move_to(cx + 30, cy - 10)
    ctx.arc(cx + 30, cy - 10, r, -math.pi / 2, -math.pi / 2 + TAU * fr)
    ctx.close_path()
    fillstroke(ctx, MINT, 8)
    big(ctx, t, "~12%", 1440, 520, 200, MINT, at=d * 0.45)
    label(ctx, "OF ALL US WAGES", 1440, 640, 54, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.55))
    bot(ctx, t, 1440, 980, 0.45, look=(-1, -0.3))


@shot("b17")
def b17(ctx, t, d):
    # "technically possible" — a switch that can be flipped, nobody flipped it yet
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    rrect(ctx, 760, 380, 400, 220, 110)
    fillstroke(ctx, hexc("3A3F5C"), 10)
    kx = 870 + 30 * math.sin(t * 3) * 0.2
    circle(ctx, kx, 490, 86)
    fillstroke(ctx, GREY, 9)
    label(ctx, "POSSIBLE", 960, 300, 80, MINT, face="Bebas Neue", bold=False)
    label(ctx, "NOT A FORECAST", 960, 760, 80, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))
    ZOE_S.draw(ctx, t, 1460, 980, -1, "think", look=(-1, -0.4), mouth="smirk")


@shot("b18")
def b18(ctx, t, d):
    # the iceberg of tasks: the top layer is exactly the beginner's to-do list
    grad(ctx, hexc("1B2A4A"), hexc("0E1A30"))
    ctx.rectangle(0, 600, W, 480)
    rgba(ctx, hexc("12325A"))
    ctx.fill()
    yb = 5 * math.sin(t * 1.3)
    ctx.new_path()
    ctx.move_to(640, 600 + yb)
    ctx.line_to(820, 280 + yb)
    ctx.line_to(960, 340 + yb)
    ctx.line_to(1100, 230 + yb)
    ctx.line_to(1300, 600 + yb)
    ctx.close_path()
    fillstroke(ctx, WHITE, 8)
    for j, s in enumerate(("COPY", "DRAFT", "BUG", "TICKET")):
        k = k_(t, 0.3 + j * 0.25, 0.3)
        card(ctx, 900 + (j % 2) * 160, 360 + (j // 2) * 120 + yb, 150, 70, MINT, 14, k)
        text(ctx, s, 900 + (j % 2) * 160, 382 + (j // 2) * 120 + yb, INK, a=k, align="center", face="Bebas Neue", size=40, bold=False)
    ctx.new_path()
    ctx.move_to(640, 600 + yb)
    ctx.line_to(520, 860 + yb)
    ctx.line_to(820, 1040 + yb)
    ctx.line_to(1240, 1040 + yb)
    ctx.line_to(1440, 820 + yb)
    ctx.line_to(1300, 600 + yb)
    ctx.close_path()
    fillstroke(ctx, hexc("3D6A9A"), 8, 0.8)
    label(ctx, "THE BEGINNER'S JOBS", 960, 160, 76, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))

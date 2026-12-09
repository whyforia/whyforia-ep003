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
ZOE_BAR = Char("maya", seed=2, skin=hexc("F1C9A5"), body=hexc("2A9D8F"), hair=hexc("7A4528"), hair_style="pony",
               apron=hexc("3F6B4F"))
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


# ======================================================================== C  the robot at the door
@shot("c1")
def c1(ctx, t, d):
    with cam(ctx, t, d, 1.15, 1.0, (960, 520), (960, 540)):
        night_room(ctx, t, wall=hexc("2B3A5C"))
        zoe_desk(ctx, t, 760, 900, 1.0, mouth="sad", action="slump", brow="sad", look=(1, 0.4))
    chapter(ctx, t, d, 2, "THE ROBOT AT THE DOOR", CORAL)
    label(ctx, "WHO SENT THIS?", 1460, 300, 70, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))


@shot("c2")
def c2(ctx, t, d):
    # a survey: 100 company icons, more than half light up mint
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    n = int(count(t, 0.3, d * 0.6, 0, 57))
    for k in range(100):
        x, y = 560 + (k % 10) * 88, 230 + (k // 10) * 70
        rrect(ctx, x - 30, y - 24, 60, 48, 8)
        fillstroke(ctx, MINT if k < n else hexc("3A3F5C"), 4)
    big(ctx, t, "57%", 1560, 560, 190, MINT, at=d * 0.6)
    label(ctx, "USE AI TO HIRE", 1560, 680, 54, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.65))
    label(ctx, "COMPANIES SURVEYED", 1000, 990, 46, GREY, face="Bebas Neue", bold=False)


@shot("c3")
def c3(ctx, t, d):
    # the robot reading a stack of applications, eyes scanning left-right
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    desk(ctx, 960, 760, 760, hexc("5A4A6A"))
    for k in range(6):
        paper(ctx, 640 + k * 6, 700 - k * 10, 220, 280, 0.04 * math.sin(k * 3))
    sc = math.sin(t * 6)
    bot(ctx, t, 1180, 740, 1.0, look=(sc, 0.6))
    paper(ctx, 1040, 560, 180, 230, -0.15 + 0.05 * sc, 5)
    label(ctx, "STEP 1: READ", 960, 200, 80, MINT, face="Bebas Neue", bold=False)


@shot("c4")
def c4(ctx, t, d):
    # three out of four: three robots stamp, one human desk stays empty
    grad(ctx, hexc("1E2247"), hexc("141734"))
    for j in range(4):
        x = 330 + j * 420
        k = k_(t, 0.2 + j * 0.3, 0.3)
        if j < 3:
            bot(ctx, t + j, x, 760, 0.7, look=(0, 0.5), angry=True, arm=0.5 * k)
            red_stamp(ctx, t, "NO", x, 430, 0.3 + j * 0.3, 70)
        else:
            chair(ctx, x, 900, -1)
            label(ctx, "HUMAN CHECK?", x, 430, 52, GREY, face="Bebas Neue", bold=False)
            label(ctx, "?", x, 700, 160, GREY, face="Bebas Neue", bold=False, a=0.5 + 0.5 * math.sin(t * 3))
    label(ctx, "3 IN 4", 960, 170, 110, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.6))


@shot("c5")
def c5(ctx, t, d):
    # the other side of the inbox: a mountain of applications for one chair
    grad(ctx, hexc("EAF4FF"), hexc("CFE0F4"))
    rnd = random.Random(5)
    for k in range(160):
        x = 960 + rnd.gauss(0, 360)
        y = 990 - abs(rnd.gauss(0, 1)) * 140 - max(0, 1 - abs(x - 960) / 900) * 120
        envelope(ctx, x, y + 5 * math.sin(t * 2 + k), 0.6, rnd.uniform(-0.5, 0.5))
    glowc(ctx, 960, 420, 200, GOLD, 0.4)
    chair(ctx, 960, 560 + 4 * math.sin(t * 2), 1, MINT)
    label(ctx, "1 OPENING", 960, 200, 84, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("c6")
def c6(ctx, t, d):
    # robots writing to robots: a bot types a letter, it flies to another bot
    grad(ctx, hexc("2B2F45"), hexc("1E2247"))
    bot(ctx, t, 420, 760, 0.95, look=(1, 0.2), talk=0.0, arm=0.4 + 0.3 * math.sin(t * 12))
    bot(ctx, t + 1.3, 1500, 760, 0.95, look=(-1, 0.2), facing=1)
    for k in range(3):
        u = ((t * 0.6 + k / 3) % 1.0)
        x = 560 + 800 * u
        y = 480 - 220 * math.sin(math.pi * u)
        envelope(ctx, x, y, 0.8, 0.3 * math.sin(u * 6), WHITE, seal=MINT)
    label(ctx, "WRITTEN BY AI", 420, 220, 56, MINT, face="Bebas Neue", bold=False)
    label(ctx, "READ BY AI", 1500, 220, 56, MINT, face="Bebas Neue", bold=False)


@shot("c7")
def c7(ctx, t, d):
    # Zoe hand-writing a cover letter, an hourglass running
    with cam(ctx, t, d, 1.0, 1.12, (900, 560), (840, 560)):
        room(ctx, t, wall=hexc("6B5A8C"), floor=hexc("5A4A3A"), wx=1500, lamp=None, poster=[GOLD])
        desk(ctx, 900, 640, 560)
        paper(ctx, 980, 600, 220, 120, 0.05, 3)
        ZOE.draw(ctx, t, 680, 900, 1, "type", look=(1, 0.5), mouth="grit", brow="down", seat=True)
        chair(ctx, 650, 900, 1)
    hx, hy = 1520, 480
    fr = clamp(t / d)
    ctx.new_path()
    ctx.move_to(hx - 110, hy - 200)
    ctx.line_to(hx + 110, hy - 200)
    ctx.line_to(hx, hy)
    ctx.line_to(hx + 110, hy + 200)
    ctx.line_to(hx - 110, hy + 200)
    ctx.line_to(hx, hy)
    ctx.close_path()
    fillstroke(ctx, hexc("D6ECFF"), 9)
    ctx.new_path()
    ctx.move_to(hx - 90 * (1 - fr), hy - 30 - 140 * (1 - fr))
    ctx.line_to(hx + 90 * (1 - fr), hy - 30 - 140 * (1 - fr))
    ctx.line_to(hx, hy - 10)
    ctx.close_path()
    rgba(ctx, GOLD)
    ctx.fill()
    ctx.new_path()
    ctx.move_to(hx - 100 * fr, hy + 190)
    ctx.line_to(hx + 100 * fr, hy + 190)
    ctx.line_to(hx, hy + 190 - 150 * fr)
    ctx.close_path()
    rgba(ctx, GOLD)
    ctx.fill()
    label(ctx, "1 HOUR", hx, 780, 70, WHITE, face="Bebas Neue", bold=False)


@shot("c8")
def c8(ctx, t, d):
    # the filter: a scanner beam crosses the letter looking for twelve words
    grad(ctx, hexc("0E2A2A"), hexc("102236"))
    paper(ctx, 960, 560, 560, 720, 0.0, 10)
    by = 220 + 680 * ((t * 1.4) % 1.0)
    ctx.rectangle(660, by - 6, 600, 12)
    rgba(ctx, MINT, 0.85)
    ctx.fill()
    glowc(ctx, 960, by, 300, MINT, 0.25)
    words = ("SYNERGY", "AGILE", "SQL", "LEADER", "PYTHON", "DRIVEN")
    for j, w in enumerate(words):
        a = k_(t, 0.2 + j * d * 0.12, 0.3)
        side = -1 if j % 2 == 0 else 1
        counter(ctx, w, 960 + side * 560, 300 + (j // 2) * 170, INK, 46, MINT)
    label(ctx, "< 1 SECOND", 960, 1030, 60, MINT, face="Bebas Neue", bold=False)


@shot("c8b")
def c8b(ctx, t, d):
    # wrong word, wrong format, a gap: three red crosses, then GONE
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    items = ("WRONG WORD", "WRONG FORMAT", "4-MONTH GAP")
    for j, s in enumerate(items):
        k = k_(t, 0.1 + j * d * 0.22, 0.3)
        y = 270 + j * 170
        card(ctx, 760, y, 760, 120, WHITE, 20, k)
        text(ctx, s, 760, y + 26, INK, a=k, align="center", face="Bebas Neue", size=70, bold=False)
        if k > 0.9:
            line(ctx, [(1210, y - 34), (1270, y + 34)], 14, CORAL)
            line(ctx, [(1270, y - 34), (1210, y + 34)], 14, CORAL)
    red_stamp(ctx, t, "GONE", 1460, 820, d * 0.75, 140)
    bot(ctx, t, 1580, 520, 0.6, look=(-1, 0.3), angry=True)


@shot("c8c")
def c8c(ctx, t, d):
    # a timeline with a gap; the robot doesn't ask
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    line(ctx, [(200, 560), (760, 560)], 16, INK)
    line(ctx, [(1160, 560), (1720, 560)], 16, INK)
    for x in (280, 480, 680, 1240, 1440, 1640):
        circle(ctx, x, 560, 22)
        fillstroke(ctx, MINT, 6)
    for x in range(800, 1130, 60):
        line(ctx, [(x, 560), (x + 30, 560)], 8, GREY)
    label(ctx, "WHY?", 960, 480, 90, CORAL, face="Bebas Neue", bold=False, shadow=False,
          a=0.3 + 0.7 * abs(math.sin(t * 2)))
    bot(ctx, t, 960, 900, 0.55, look=(0, 0.5))
    label(ctx, "never asks", 960, 1040, 48, INK, shadow=False, a=k_(t, d * 0.5))


@shot("c9")
def c9(ctx, t, d):
    # five recruiters, one thumbs-up
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    ctx.rectangle(0, 940, W, 140)
    rgba(ctx, hexc("B9C6D8"))
    ctx.fill()
    for j in range(5):
        ch = Char("woman" if j % 2 else "man", seed=30 + j)
        ch.L["h"] = 0.78
        x = 280 + j * 340
        conf = j == 2
        ch.draw(ctx, t + j * 0.6, x, 960, 1 if j < 2 else -1, "cheer" if conf else "shrug", look=(0, -0.2),
                mouth="grin" if conf else "flat", brow=None if conf else "sad")
    label(ctx, "1 IN 5 VERY CONFIDENT", 960, 150, 84, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("c10")
def c10(ctx, t, d):
    # the other four: fingers crossed
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    for j in range(4):
        x, y = 360 + j * 400, 540 + 14 * math.sin(t * 2 + j)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(0.1 * math.sin(t * 3 + j))
        for side in (-1, 1):
            ctx.save()
            ctx.rotate(side * 0.35)
            rrect(ctx, -26, -170, 52, 220, 26)
            fillstroke(ctx, Char.SKINS[j], 7)
            ctx.restore()
        ctx.restore()
    label(ctx, "JUST HOPING", 960, 900, 100, AMBER, face="Bebas Neue", bold=False)


@shot("c11")
def c11(ctx, t, d):
    # the vicious circle: applications and filters chasing each other faster and faster
    grad(ctx, hexc("1E2247"), hexc("101330"))
    sp = 0.6 + 1.6 * clamp(t / d)
    ph = t * sp
    circle(ctx, 960, 540, 330)
    ctx.set_line_width(10)
    rgba(ctx, hexc("3A3F5C"))
    ctx.stroke()
    for k in range(6):
        an = ph + k * TAU / 6
        x, y = 960 + 330 * math.cos(an), 540 + 330 * math.sin(an)
        if k % 2 == 0:
            envelope(ctx, x, y, 0.7, an + math.pi / 2)
        else:
            bot(ctx, t, x, y + 80, 0.32, look=(math.cos(an + 1.5), 0))
    label(ctx, "MORE APPLICATIONS", 960, 470, 50, WHITE, face="Bebas Neue", bold=False)
    label(ctx, "STRICTER FILTERS", 960, 640, 50, MINT, face="Bebas Neue", bold=False)


# ======================================================================== D  entry level, five years' experience
@shot("d1")
def d1(ctx, t, d):
    with cam(ctx, t, d, 1.08, 1.0, (960, 560), (960, 540)):
        day_sky(ctx, t, top=hexc("8FD3FF"), bot=hexc("FFE9C7"))
        ctx.rectangle(-200, 900, W + 400, 300)
        rgba(ctx, hexc("C9A77F"))
        ctx.fill()
        LEO.draw(ctx, t, 1060, 920, -1, "hold", look=(-1, -0.1), mouth="grin", prop="book")
        k = k_(t, 0.3, 0.6)
        ctx.save()
        ctx.translate(1500, 380)
        ctx.rotate(0.06 * math.sin(t))
        card(ctx, 0, 0, 380, 270, PAPER, 18, k)
        text(ctx, "B.Sc.", 0, -40, INK, a=k, align="center", face="Bebas Neue", size=70, bold=False)
        text(ctx, "COMPUTER SCIENCE", 0, 40, INK, a=k, align="center", face="Bebas Neue", size=44, bold=False)
        circle(ctx, 120, 90, 30)
        fillstroke(ctx, GOLD, 5, k)
        ctx.restore()
    chapter(ctx, t, d, 3, "ENTRY LEVEL, 5 YEARS", GOLD)
    label(ctx, "LEO, 23", 540, 980, 84, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.4))


@shot("d2")
def d2(ctx, t, d):
    # the job ad with the contradiction circled
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    card(ctx, 820, 540, 900, 760, WHITE, 30)
    text(ctx, "JUNIOR DEVELOPER", 820, 270, INK, align="center", face="Bebas Neue", size=90, bold=False)
    for j in range(4):
        line(ctx, [(430, 360 + j * 60), (1150 - j * 70, 360 + j * 60)], 10, hexc("CBD6E4"))
    text(ctx, "REQUIRED: 3-5 YEARS", 820, 690, CORAL, align="center", face="Bebas Neue", size=80, bold=False)
    k = clamp((t - d * 0.4) / 0.6)
    if k > 0:
        ctx.new_path()
        ctx.save()
        ctx.translate(820, 662)
        ctx.scale(1.6, 0.55)
        ctx.arc(0, 0, 250, -1.2, -1.2 + TAU * k)
        ctx.restore()
        ctx.set_line_width(10)
        rgba(ctx, CORAL)
        ctx.stroke()
    LEO.draw(ctx, t, 1560, 1000, -1, "idle", look=(-1, -0.3), mouth="open" if t > d * 0.5 else "flat",
             brow="up", fear=0.4)


@shot("d3")
def d3(ctx, t, d):
    # ENTRY LEVEL. 5 YEARS. — two words stamped, a typo-check that comes back clean
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    big(ctx, t, "ENTRY LEVEL", 960, 380, 170, WHITE, at=0.1)
    big(ctx, t, "5 YEARS", 960, 620, 170, GOLD, at=d * 0.3)
    if t > d * 0.6:
        k = k_(t, d * 0.6, 0.3)
        card(ctx, 960, 860, 520, 110, MINT, 22, k)
        text(ctx, "NOT A TYPO", 960, 886, INK, a=k, align="center", face="Bebas Neue", size=70, bold=False)


@shot("d4")
def d4(ctx, t, d):
    # twelve towers, a pair of binoculars sweeping them
    grad(ctx, hexc("1B2A4A"), hexc("2E3A6A"))
    for j in range(12):
        x = 160 + j * 136
        h = 300 + 160 * ((j * 7) % 5) / 4
        rrect(ctx, x - 56, 900 - h, 112, h, 8)
        fillstroke(ctx, hexc("3A4A7A"), 6)
        for r in range(int(h // 60)):
            for c_ in (0, 1):
                ctx.rectangle(x - 36 + c_ * 40, 900 - h + 30 + r * 60, 26, 30)
                rgba(ctx, GOLD if (j + r + c_) % 3 else hexc("5A6A9A"))
                ctx.fill()
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("141734"))
    ctx.fill()
    bx = 960 + 600 * math.sin(t * 0.9)
    for dx in (-60, 60):
        circle(ctx, bx + dx, 210, 58)
        fillstroke(ctx, INK, 10)
        circle(ctx, bx + dx, 210, 38)
        rgba(ctx, SKYB, 0.6)
        ctx.fill()
    label(ctx, "THE 12 BIGGEST TECH COMPANIES", 960, 1010, 56, WHITE, face="Bebas Neue", bold=False)


@shot("d5")
def d5(ctx, t, d):
    # new-grad hires 2019 vs now: a tall column shrinks to a third
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("B9C6D8"))
    ctx.fill()
    for j, (x, h, lab, col) in enumerate(((700, 620, "2019", SKYB), (1220, 620 * (1 - 0.65 * k_(t, 0.3, d * 0.6)), "NOW", CORAL))):
        rrect(ctx, x - 130, 900 - h, 260, h, 18)
        fillstroke(ctx, col, 9)
        label(ctx, lab, x, 980, 70, INK, face="Bebas Neue", bold=False, shadow=False)
    big(ctx, t, "-65%", 1220, 160, 150, CORAL, at=d * 0.6)
    label(ctx, "NEW GRADS HIRED", 460, 160, 54, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("d6")
def d6(ctx, t, d):
    # startups: a garage sign, fewer chairs each second
    day_sky(ctx, t, top=hexc("FFD9A8"), bot=hexc("FFF0D6"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    rrect(ctx, 360, 360, 1200, 540, 20)
    fillstroke(ctx, hexc("C0392B"), 10)
    rrect(ctx, 420, 470, 1080, 430, 10)
    rgba(ctx, hexc("3A2E4A"))
    ctx.fill()
    card(ctx, 960, 400, 420, 90, GOLD, 16)
    text(ctx, "STARTUP", 960, 424, INK, align="center", face="Bebas Neue", size=64, bold=False)
    left = 4 - int(count(t, 0.3, d * 0.6, 0, 3))
    for j in range(left):
        chair(ctx, 560 + j * 260, 890, 1, MINT)
    big(ctx, t, "-76%", 960, 700, 170, CORAL, at=d * 0.55)


@shot("d7")
def d7(ctx, t, d):
    # meanwhile they kept hiring people with a few years behind them: a welcome mat for seniors
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, WOOD2)
    ctx.fill()
    door(ctx, 1500, 880, 260, 460, 0.8 + 0.1 * math.sin(t * 2), sign="WELCOME", sign_col=MINT)
    walk(SEN, ctx, t, d, 420, 1180, 885, mouth="smile")
    card(ctx, 960, 110, 420, 110, INK, 22)
    label(ctx, "2-5 YEARS: YES", 960, 134, 64, MINT, face="Bebas Neue", bold=False, shadow=False)


@shot("d8")
def d8(ctx, t, d):
    # one senior with a robot sidekick doing the junior's desk
    with cam(ctx, t, d, 1.0, 1.08, (960, 560), (1000, 540)):
        grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
        ctx.rectangle(-200, 900, W + 400, 300)
        rgba(ctx, hexc("B9C6D8"))
        ctx.fill()
        desk(ctx, 700, 660, 420)
        laptop(ctx, t, 720, 660, 0.9, facing=-1)
        SEN.draw(ctx, t, 520, 900, 1, "type", look=(1, 0.2), mouth="smile", seat=True)
        chair(ctx, 500, 900, 1)
        desk(ctx, 1360, 660, 420, hexc("A0A0B0"))
        card(ctx, 1360, 560, 300, 80, GREY, 14)
        text(ctx, "JUNIOR", 1360, 580, WHITE, align="center", face="Bebas Neue", size=50, bold=False)
        bot(ctx, t, 1360, 640, 0.55, look=(-1, 0.3), arm=0.4 + 0.3 * math.sin(t * 9))


def interview_room(ctx, t):
    grad(ctx, hexc("F6E7D2"), hexc("EAD2B0"))
    ctx.rectangle(-200, 880, W + 400, 300)
    rgba(ctx, hexc("B98F64"))
    ctx.fill()
    rrect(ctx, 1380, 170, 360, 240, 14)
    fillstroke(ctx, hexc("A6D8F5"), 8)
    line(ctx, [(1560, 170), (1560, 410)], 7, INK)
    rrect(ctx, 760, 640, 420, 26, 8)
    fillstroke(ctx, hexc("8A5632"), 7)
    line(ctx, [(800, 666), (800, 880)], 12, INK)
    line(ctx, [(1140, 666), (1140, 880)], 12, INK)


@shot("d8b")
def d8b(ctx, t, d):
    with cam(ctx, t, d, 1.0, 1.1, (960, 560), (960, 560)):
        interview_room(ctx, t)
        chair(ctx, 600, 890, 1)
        LEO.draw(ctx, t, 640, 890, 1, "talk", look=(1, -0.1), mouth="talk", talk=0.4, seat=True)
        chair(ctx, 1320, 890, -1)
        MGR.draw(ctx, t, 1300, 890, -1, "idle", look=(-1, -0.1), mouth="smile", seat=True)
        paper(ctx, 960, 610, 160, 90, 0.08, 2)
    label(ctx, "THE INTERVIEW", 960, 150, 80, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.2))


@shot("d8c")
def d8c(ctx, t, d):
    # the manager speaks: speech bubble with the kind no
    with cam(ctx, t, d, 1.12, 1.18, (1180, 560), (1220, 560)):
        interview_room(ctx, t)
        chair(ctx, 1320, 890, -1)
        MGR.draw(ctx, t, 1300, 890, -1, "talk", look=(-1, -0.1), mouth="talk", talk=0.8, brow="sad", seat=True)
    bubble(ctx, 560, 330, 760, 300, WHITE, tail=1)
    text(ctx, "We loved you, but...", 560, 300, INK, align="center", face="Fredoka", size=54)
    text(ctx, "someone who already", 560, 370, INK, align="center", face="Fredoka", size=46, bold=False, a=k_(t, d * 0.4))
    text(ctx, "knew the job.", 560, 425, INK, align="center", face="Fredoka", size=46, bold=False, a=k_(t, d * 0.4))


@shot("d8d")
def d8d(ctx, t, d):
    # Leo's question: a loop arrow between EXPERIENCE and FIRST JOB
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    cx, cy, r = 1180, 520, 250
    an = t * 1.6
    for j, (s, col) in enumerate((("FIRST JOB", MINT), ("EXPERIENCE", GOLD))):
        a = math.pi * j
        counter(ctx, s, cx + r * math.cos(a), cy + r * math.sin(a) * 0.55, INK, 56, col)
    for a0 in (math.pi + 0.5, 0.5):
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(1, 0.9)
        ctx.arc(0, 0, r, a0, a0 + math.pi - 1.0)
        ctx.restore()
        ctx.set_line_width(12)
        rgba(ctx, WHITE)
        ctx.stroke()
    a = an % TAU
    if math.sin(a) < 0 and abs(math.cos(a)) < 0.85 or math.sin(a) > 0 and abs(math.cos(a)) < 0.85:
        circle(ctx, cx + r * math.cos(a), cy + 0.9 * r * math.sin(a), 18)
        fillstroke(ctx, CORAL, 5)
    LEO.draw(ctx, t, 420, 1000, 1, "shrug", look=(1, -0.3), mouth="talk", talk=0.6, brow="sad")


@shot("d8e")
def d8e(ctx, t, d):
    # silence: the manager has no answer, a question mark hangs between them
    with cam(ctx, t, d, 1.0, 1.06, (960, 560), (960, 540)):
        interview_room(ctx, t)
        chair(ctx, 600, 890, 1)
        LEO.draw(ctx, t, 640, 890, 1, "idle", look=(1, 0), mouth="flat", brow="sad", seat=True)
        chair(ctx, 1320, 890, -1)
        MGR.draw(ctx, t, 1300, 890, -1, "shrug", look=(-1, 0.2), mouth="sad", brow="sad", seat=True)
    label(ctx, "?", 960, 420 + 10 * math.sin(t * 2), 220, CORAL, face="Bebas Neue", bold=False, a=k_(t, 0.3))
    label(ctx, "NOBODY HAS AN ANSWER", 960, 1010, 60, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.5))


@shot("d9")
def d9(ctx, t, d):
    # one company decides: one light switches off; then every company does it
    grad(ctx, hexc("1B2A4A"), hexc("101330"))
    n = 1 + int(count(t, d * 0.45, d * 0.45, 0, 23))
    for j in range(24):
        x, y = 260 + (j % 8) * 200, 300 + (j // 8) * 220
        rrect(ctx, x - 70, y - 70, 140, 140, 18)
        off = j < n
        fillstroke(ctx, hexc("2B2F45") if off else GOLD, 7)
        label(ctx, "JR", x, y + 22, 54, GREY if off else INK, face="Bebas Neue", bold=False, shadow=False)
    label(ctx, "ONE COMPANY" if n < 3 else "EVERY COMPANY", 960, 990, 70, WHITE, face="Bebas Neue", bold=False)


@shot("d10")
def d10(ctx, t, d):
    # where do seniors come from: a senior's photo that rewinds to a junior five years ago
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    k = clamp((t - d * 0.3) / (d * 0.4))
    card(ctx, 960, 520, 520, 640, WHITE, 24)
    ctx.save()
    ctx.rectangle(720, 220, 480, 580)
    ctx.clip()
    grad(ctx, hexc("A6D8F5"), hexc("D6ECFF"), 220, 800)
    (SEN if k < 0.5 else LEO).draw(ctx, t, 960, 1120, 1, "wave", look=(0, -0.2), mouth="grin")
    ctx.restore()
    label(ctx, "SENIOR" if k < 0.5 else "JUNIOR · 5 YEARS AGO", 960, 900, 60, INK, face="Bebas Neue", bold=False, shadow=False)
    ctx.new_path()
    ctx.arc(1420, 420, 90, -2.5, -2.5 + 4.6 * k)
    ctx.set_line_width(12)
    rgba(ctx, CORAL)
    ctx.stroke()


@shot("d11")
def d11(ctx, t, d):
    # cut the bottom of the ladder; five years on, the middle fades too
    day_sky(ctx, t, top=hexc("A6D8F5"), bot=hexc("FFEFD6"))
    ctx.rectangle(0, 960, W, 120)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    yrs = int(count(t, d * 0.25, d * 0.6, 0, 5))
    gone = 2 + yrs
    ladder(ctx, 960, 40, 960, 280, 10, gone, fade=0.0)
    counter(ctx, f"+{yrs} YEARS", 1460, 300, WHITE, 70, CORAL)
    label(ctx, "NO MIDDLE", 520, 520, 100, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.8))
    if t < d * 0.3:
        line(ctx, [(780, 900), (1140, 870)], 8, GREY)


@shot("d12")
def d12(ctx, t, d):
    # the number that answers the title: a sealed envelope with a question mark, spotlight
    grad(ctx, hexc("1E2247"), hexc("101330"))
    spotlight(ctx, 960, 900, 420)
    envelope(ctx, 960, 560 + 10 * math.sin(t * 2), 2.4, 0.05 * math.sin(t), PAPER, seal=CORAL)
    label(ctx, "THE NUMBER", 960, 230, 90, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.2))
    label(ctx, "THAT ANSWERS THE TITLE", 960, 320, 60, GOLD, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))


# ======================================================================== E  "just apply harder"
@shot("e1")
def e1(ctx, t, d):
    # the advice everyone gives: three adults pointing TRY HARDER
    grad(ctx, hexc("FFE9C7"), hexc("FFD9A8"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("E0A866"))
    ctx.fill()
    for j, ch in enumerate((BOSS, SEN, MGR)):
        ch.draw(ctx, t + j, 1180 + j * 230, 920, -1, "point", look=(-1, -0.2), mouth="talk", talk=0.7)
    ZOE.draw(ctx, t, 520, 920, 1, "idle", look=(1, -0.2), mouth="flat", brow="sad")
    bubble(ctx, 1400, 120, 560, 170, WHITE, tail=1)
    text(ctx, "TRY HARDER!", 1400, 150, CORAL, align="center", face="Bebas Neue", size=90, bold=False)
    chapter(ctx, t, d, 4, "JUST APPLY HARDER", SKYB)


@shot("e2")
def e2(ctx, t, d):
    # a counting machine that clicks each application
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    rrect(ctx, 560, 300, 800, 480, 40)
    fillstroke(ctx, hexc("3A3F5C"), 10)
    rrect(ctx, 640, 380, 640, 180, 20)
    rgba(ctx, hexc("0E2A2A"))
    ctx.fill()
    n = int(t * 37) % 100000
    text(ctx, f"{12000 + n:,}", 960, 510, MINT, align="center", face="Bebas Neue", size=150, bold=False)
    for k in range(3):
        u = (t * 0.9 + k / 3) % 1
        envelope(ctx, 300 + 300 * u, 700 - 100 * u, 0.7, 0.2)
    label(ctx, "EVERY APPLICATION, COUNTED", 960, 900, 60, WHITE, face="Bebas Neue", bold=False)


@shot("e3")
def e3(ctx, t, d):
    # class of 2024: a stack grows +64%
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("B9C6D8"))
    ctx.fill()
    for j, (x, n, lab) in enumerate(((700, 10, "2023"), (1220, int(count(t, 0.3, d * 0.6, 10, 16.4)), "2024"))):
        for k in range(n):
            rrect(ctx, x - 120, 880 - k * 44, 240, 38, 8)
            fillstroke(ctx, WHITE if j == 0 else hexc("FFE6A8"), 5)
        label(ctx, "CLASS OF " + lab, x, 980, 56, INK, face="Bebas Neue", bold=False, shadow=False)
    big(ctx, t, "+64%", 1560, 300, 160, CORAL, at=d * 0.6)


@shot("e4")
def e4(ctx, t, d):
    # class of 2025: another +24% stacked on top, a crane lowering it
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("B9C6D8"))
    ctx.fill()
    x = 960
    for k in range(16):
        rrect(ctx, x - 120, 880 - k * 34, 240, 30, 8)
        fillstroke(ctx, hexc("FFE6A8"), 5)
    yl = 880 - 16 * 34 - 4 * 34 - 260 * (1 - k_(t, 0.2, d * 0.6))
    for k in range(4):
        rrect(ctx, x - 120, yl + 3 * 34 - k * 34, 240, 30, 8)
        fillstroke(ctx, MINT, 5)
    line(ctx, [(x, -20), (x, yl - 20)], 6, INK)
    big(ctx, t, "+24%", 1400, 360, 160, MINT, at=d * 0.65)
    label(ctx, "CLASS OF 2025", 960, 980, 56, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("e5")
def e5(ctx, t, d):
    # almost double: the stamp NOT LAZY on Zoe's tired, determined pose
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    for k in range(18):
        envelope(ctx, 1320 + 18 * math.sin(k * 1.9), 930 - k * 40, 1.15, 0.08 * math.sin(k * 2.1))
    ZOE.draw(ctx, t, 620, 1000, 1, "hold", look=(1, -0.3), mouth="grit", brow="down")
    big(ctx, t, "ALMOST x2", 900, 220, 150, GOLD, at=0.2)
    red_stamp(ctx, t, "NOT LAZY", 900, 500, d * 0.55, 120, rot=-0.1, col=MINT)


@shot("e6")
def e6(ctx, t, d):
    # job posts: a corridor of six doors, one bricks itself up
    grad(ctx, hexc("3A3560"), hexc("26233A"))
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, hexc("2B2440"))
    ctx.fill()
    for j in range(6):
        x = 250 + j * 284
        door(ctx, x, 880, 180, 340, 0.4 if j != 3 else 0.0)
        if j == 3:
            k = k_(t, d * 0.3, d * 0.4)
            for r in range(int(8 * k)):
                for c_ in range(3):
                    rrect(ctx, x - 90 + c_ * 60 + (30 if r % 2 else 0) * 0, 880 - 42 - r * 42, 58, 40, 4)
                    fillstroke(ctx, BRICK, 4)
    label(ctx, "1 IN 6 GONE", 960, 200, 100, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.5))


@shot("e7")
def e7(ctx, t, d):
    # more hands, fewer doors: many hands reach for one doorknob
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    door(ctx, 960, 980, 300, 560, 0.0)
    for k in range(9):
        an = math.pi + k * math.pi / 8
        bx, by = 960 + 640 * math.cos(an) * 0.9, 700 + 400 * math.sin(an) * 0.6
        tx, ty = 960 + 120 * math.cos(an), 700 + 60 * math.sin(an)
        reach = 0.75 + 0.1 * math.sin(t * 3 + k)
        ex, ey = bx + (tx - bx) * reach, by + (ty - by) * reach
        line(ctx, [(bx, by), (ex, ey)], 30, Char.SKINS[k % 5])
        circle(ctx, ex, ey, 24)
        fillstroke(ctx, Char.SKINS[k % 5], 6)
    label(ctx, "PESSIMISTIC: MOST OF THIS CLASS", 960, 140, 64, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))


@shot("e8")
def e8(ctx, t, d):
    # hired... somewhere the degree wasn't needed: a graduation cap on a shelf-stacker
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    for r in range(3):
        rrect(ctx, 960, 300 + r * 200, 760, 24, 6)
        fillstroke(ctx, hexc("8A5632"), 6)
        for c_ in range(6):
            rrect(ctx, 990 + c_ * 120, 220 + r * 200, 90, 80, 10)
            fillstroke(ctx, (CORAL, MINT, GOLD, SKYB)[(r + c_) % 4], 5)
    LEO.draw(ctx, t, 720, 920, 1, "reach", look=(1, -0.5), mouth="flat", brow="sad")
    k = k_(t, 0.3)
    ctx.save()
    ctx.translate(380, 360 + 8 * math.sin(t * 2))
    rrect(ctx, -120, -20, 240, 40, 6)
    fillstroke(ctx, INK, 4, k)
    ctx.new_path()
    ctx.move_to(-150, -20)
    ctx.line_to(0, -80)
    ctx.line_to(150, -20)
    ctx.line_to(0, 40)
    ctx.close_path()
    fillstroke(ctx, INK, 4, k)
    ctx.restore()
    label(ctx, "DEGREE NOT NEEDED", 380, 520, 54, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))


@shot("e9")
def e9(ctx, t, d):
    # more than four in ten: ten graduates, four light up coral
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    n = int(count(t, 0.3, d * 0.5, 0, 4.25))
    for k in range(10):
        x = 240 + k * 160
        mini(ctx, x, 700, 1.5, CORAL if k < n else hexc("5A6A9A"), t=t, seed=k, mouth=-1 if k < n else 0)
        ctx.new_path()
        ctx.move_to(x - 40, 500)
        ctx.line_to(x, 480)
        ctx.line_to(x + 40, 500)
        ctx.line_to(x, 520)
        ctx.close_path()
        rgba(ctx, INK)
        ctx.fill()
    big(ctx, t, "4+ IN 10", 960, 300, 170, CORAL, at=d * 0.55)
    label(ctx, "RECENT GRADS IN JOBS THAT DON'T NEED A DEGREE", 960, 900, 48, WHITE, face="Bebas Neue", bold=False)


@shot("e10")
def e10(ctx, t, d):
    # the barista with a diploma: the diploma used as a tray
    with cam(ctx, t, d, 1.0, 1.12, (960, 560), (1000, 520)):
        cafe(ctx, t, day=True)
        ZOE_BAR.draw(ctx, t, 1000, 860, -1, "hold", look=(-1, -0.1), mouth="smile")
        k = 0.06 * math.sin(t * 2)
        ctx.save()
        ctx.translate(760, 560)
        ctx.rotate(k)
        card(ctx, 0, 0, 260, 170, PAPER, 12)
        text(ctx, "DIPLOMA", 0, -30, INK, align="center", face="Bebas Neue", size=48, bold=False)
        for j in range(2):
            rrect(ctx, -80 + j * 100, -10 - 80, 60, 70, 10)
            fillstroke(ctx, WHITE, 5)
            steam(ctx, t + j, -50 + j * 100, -100, 0.6)
        ctx.restore()


@shot("e11")
def e11(ctx, t, d):
    # Zoe: mornings at the café, nights at the laptop (split day/night)
    for side in (0, 1):
        ctx.save()
        ctx.rectangle(side * 960, 0, 960, H)
        ctx.clip()
        if side == 0:
            grad(ctx, hexc("FFE9C7"), hexc("FFD9A8"))
            sun_y = 240 + 10 * math.sin(t)
            circle(ctx, 200, sun_y, 70)
            fillstroke(ctx, GOLD, 7)
            ZOE_BAR.draw(ctx, t, 480, 980, 1, "hold", look=(1, -0.1), mouth="smile", prop="cup")
            label(ctx, "7 AM", 720, 180, 90, INK, face="Bebas Neue", bold=False, shadow=False)
        else:
            grad(ctx, hexc("1E2247"), hexc("101330"))
            moon(ctx, t, 1760, 200, 50)
            desk(ctx, 1520, 700, 360)
            laptop(ctx, t, 1540, 700, 0.8, facing=-1)
            glowc(ctx, 1480, 560, 200, SKYB, 0.3)
            ZOE.draw(ctx, t, 1340, 980, 1, "type", look=(1, 0.3), mouth="flat", seat=True, glow=SKYB)
            label(ctx, "11 PM", 1200, 180, 90, WHITE, face="Bebas Neue", bold=False)
        ctx.restore()
    line(ctx, [(960, -20), (960, H + 20)], 14, INK)


@shot("e12")
def e12(ctx, t, d):
    # her parents' first job: one letter and a handshake, sepia
    grad(ctx, hexc("E8D3A8"), hexc("CFB585"))
    old1 = Char("eighties_m", seed=41, skin=hexc("F1C9A5"))
    old2 = Char("banker", seed=42, skin=hexc("D9A77F"))
    old1.draw(ctx, t, 760, 960, 1, "reach", look=(1, 0), mouth="grin")
    old2.draw(ctx, t, 1160, 960, -1, "reach", look=(-1, 0), mouth="grin")
    envelope(ctx, 960, 220 + 8 * math.sin(t * 2), 1.2, 0.05, PAPER, seal=CORAL)
    label(ctx, "1 LETTER", 960, 110, 80, INK, face="Bebas Neue", bold=False, shadow=False)
    label(ctx, "THEN", 260, 1000, 90, hexc("7A5A3A"), face="Bebas Neue", bold=False, shadow=False)


@shot("e13")
def e13(ctx, t, d):
    # Zoe and her 112: the counter beside a growing wall of letters, a voice-over TRY HARDER echo
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    for k in range(112):
        x, y = 1000 + (k % 14) * 58, 880 - (k // 14) * 74
        if k / 112 > k_(t, 0, d * 0.5):
            break
        envelope(ctx, x, y, 0.3, 0.1 * math.sin(k))
    ZOE.draw(ctx, t, 520, 1000, 1, "slump", look=(1, -0.2), mouth="sad", brow="sad")
    counter(ctx, "112", 1400, 180, WHITE, 90, CORAL)
    for j in range(3):
        a = 0.6 * k_(t, d * 0.4 + j * 0.3) * (1 - j * 0.25)
        label(ctx, "try harder", 300 + j * 80, 110 + j * 70, 56 - j * 8, GREY, a=a)
    label(ctx, "NOW", 260, 1010, 90, WHITE, face="Bebas Neue", bold=False)


# ======================================================================== F  the part nobody tells you
@shot("f1")
def f1(ctx, t, d):
    # the other half of the iceberg comes up from the water
    grad(ctx, hexc("1B2A4A"), hexc("0E1A30"))
    rise = 260 * k_(t, 0.3, d * 0.6)
    ctx.rectangle(0, 620, W, 460)
    rgba(ctx, hexc("12325A"))
    ctx.fill()
    ctx.new_path()
    ctx.move_to(700, 620 - rise)
    ctx.line_to(600, 860 - rise)
    ctx.line_to(820, 1040 - rise)
    ctx.line_to(1200, 1040 - rise)
    ctx.line_to(1380, 840 - rise)
    ctx.line_to(1240, 620 - rise)
    ctx.close_path()
    fillstroke(ctx, hexc("5D8ABA"), 8)
    for j, s in enumerate(("FROZEN MARKET", "REMOTE WORK", "AI")):
        a = k_(t, d * 0.4 + j * 0.25)
        counter(ctx, s, 960, 700 - rise + j * 100, INK, 46, (SKYB, GOLD, MINT)[j])
    chapter(ctx, t, d, 5, "THE PART NOBODY TELLS YOU", ROSE)


@shot("f2")
def f2(ctx, t, d):
    # pattern, not proof: dots line up, a magnifier says CORRELATION
    grad(ctx, hexc("FFF6E5"), hexc("FFE4C2"))
    rnd = random.Random(2)
    for k in range(40):
        x = 300 + k * 32
        y = 800 - k * 12 + rnd.gauss(0, 50)
        circle(ctx, x, y, 12)
        fillstroke(ctx, SKYB, 4)
    line(ctx, [(300, 800), (1560, 330)], 8, CORAL)
    card(ctx, 1380, 780, 520, 120, INK, 22)
    label(ctx, "PATTERN, NOT PROOF", 1380, 805, 60, GOLD, face="Bebas Neue", bold=False, shadow=False)
    SCI = Char("scientist", seed=5, skin=hexc("EAC6A0"))
    SCI.L["h"] = 0.75
    SCI.draw(ctx, t, 300, 1040, 1, "point", look=(1, -0.4), mouth="talk", talk=0.6)


@shot("f3")
def f3(ctx, t, d):
    # the frozen job market: an office covered in ice, icicles dripping
    grad(ctx, hexc("D6ECFF"), hexc("A6D0F0"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("E8F4FF"))
    ctx.fill()
    rrect(ctx, 360, 260, 1200, 640, 20)
    fillstroke(ctx, hexc("B9D8F0"), 10)
    for k in range(14):
        x = 400 + k * 84
        ln = 60 + 40 * ((k * 5) % 3) + 6 * math.sin(t * 2 + k)
        ctx.new_path()
        ctx.move_to(x - 18, 262)
        ctx.line_to(x + 18, 262)
        ctx.line_to(x, 262 + ln)
        ctx.close_path()
        fillstroke(ctx, WHITE, 4)
        dy = (t * 120 + k * 60) % 300
        circle(ctx, x, 262 + ln + dy, 6)
        rgba(ctx, SKYB)
        ctx.fill()
    label(ctx, "LOW HIRE, LOW FIRE", 960, 600, 110, hexc("1E3A5A"), face="Bebas Neue", bold=False, shadow=False)


@shot("f4")
def f4(ctx, t, d):
    # a turnstile frozen in both directions
    grad(ctx, hexc("2E3A5C"), hexc("1E2247"))
    for j, (x, lab) in enumerate(((620, "IN"), (1300, "OUT"))):
        circle(ctx, x, 520, 180)
        fillstroke(ctx, hexc("3A4A7A"), 10)
        for k in range(3):
            an = k * TAU / 3 + 0.03 * math.sin(t * 9)
            line(ctx, [(x, 520), (x + 170 * math.cos(an), 520 + 170 * math.sin(an))], 16, GREY)
        label(ctx, lab, x, 800, 90, WHITE, face="Bebas Neue", bold=False)
        label(ctx, "STUCK", x, 890, 56, SKYB, face="Bebas Neue", bold=False, a=k_(t, 0.4 + j * 0.4))


@shot("f5")
def f5(ctx, t, d):
    # inside, seated people keep their chairs; outside, Leo waits in the cold
    grad(ctx, hexc("1E2247"), hexc("141734"))
    rrect(ctx, 760, 220, 1020, 680, 20)
    fillstroke(ctx, hexc("FFE6A8"), 10)
    for j in range(3):
        x = 900 + j * 300
        chair(ctx, x, 890, 1, hexc("8A5632"))
        (SEN, BOSS, MGR)[j].draw(ctx, t + j, x + 20, 890, 1, "idle", look=(0, 0), mouth="smile", seat=True)
    LEO.draw(ctx, t, 420, 960, 1, "cower", look=(1, -0.2), mouth="grit", brow="sad", fear=0.5)
    for k in range(20):
        x = (k * 97 + t * 30) % 700
        y = (k * 53 + t * 90) % 1080
        circle(ctx, x, y, 5)
        rgba(ctx, WHITE, 0.8)
        ctx.fill()


@shot("f6")
def f6(ctx, t, d):
    # remote work: learning through a tiny video window
    grad(ctx, hexc("2B2F45"), hexc("1E2247"))
    rrect(ctx, 360, 200, 1200, 700, 30)
    fillstroke(ctx, hexc("3A3F5C"), 10)
    rrect(ctx, 400, 240, 1120, 620, 18)
    rgba(ctx, hexc("D6ECFF"))
    ctx.fill()
    rrect(ctx, 1220, 640, 260, 180, 14)
    fillstroke(ctx, hexc("A6D8F5"), 5)
    ctx.save()
    ctx.rectangle(1220, 640, 260, 180)
    ctx.clip()
    s2 = Char("man", seed=12, skin=hexc("EAC6A0"), body=hexc("34495E"), hair=hexc("B8B8C4"), scale=0.28)
    s2.draw(ctx, t, 1350, 900, 1, "talk", look=(0, 0), mouth="talk", talk=0.7)
    ctx.restore()
    label(ctx, "?", 800, 560, 200, GREY, face="Bebas Neue", bold=False, a=0.5 + 0.4 * math.sin(t * 2))
    label(ctx, "(SCREEN SHARE PAUSED)", 800, 760, 44, GREY, face="Bebas Neue", bold=False, shadow=False)


@shot("f7")
def f7(ctx, t, d):
    # harder to give, easier to skip: a scale tips as a robot hops on
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    k = k_(t, d * 0.4, 0.6)
    tilt = -0.25 * k
    ctx.save()
    ctx.translate(960, 560)
    ctx.rotate(tilt)
    line(ctx, [(-520, 0), (520, 0)], 20, INK)
    for side, s, col in ((-1, "TRAIN A JUNIOR", AMBER), (1, "SKIP IT", MINT)):
        rrect(ctx, side * 420 - 140, 20, 280, 40, 10)
        fillstroke(ctx, col, 6)
        label(ctx, s, side * 420, -30, 48, INK, face="Bebas Neue", bold=False, shadow=False)
    ctx.restore()
    line(ctx, [(960, 560), (960, 900)], 22, INK)
    if k > 0:
        bot(ctx, t, 960 + 410 * math.cos(tilt), 560 + 410 * math.sin(tilt) - 60 + 10, 0.35)


@shot("f7b")
def f7b(ctx, t, d):
    # musical chairs: the music stopped; a robot carries chairs away
    grad(ctx, hexc("3A2E5C"), hexc("26233A"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("2B2440"))
    ctx.fill()
    for j in range(4):
        chair(ctx, 520 + j * 240, 900, 1 if j % 2 else -1, MINT)
    for j, ch in enumerate((ZOE_S, LEO_S, ZOE_S, LEO_S, ZOE_S, LEO_S)):
        an = j * TAU / 6 + 0.25 * math.sin(t)
        x = 880 + 560 * math.cos(an) * 0.9
        ch.draw(ctx, t + j, x, 980, -1 if math.cos(an) > 0 else 1, "idle", look=(0, 0), mouth="oh", brow="up")
    walk_x = 1460 + 200 * clamp(t / d)
    bot(ctx, t, walk_x, 760, 0.6, look=(1, 0), facing=1, arm=0.8)
    chair(ctx, walk_x + 60, 700, 1, MINT)
    ellipse(ctx, 240, 330, 34, 26)
    rgba(ctx, GREY, 0.6)
    ctx.fill()
    line(ctx, [(272, 330), (272, 200)], 10, GREY)
    line(ctx, [(180, 200), (340, 360)], 14, CORAL)
    label(ctx, "MUSIC STOPPED", 260, 460, 50, CORAL, face="Bebas Neue", bold=False, a=k_(t, 0.2))


@shot("f8")
def f8(ctx, t, d):
    # some good news: a small sun breaks through clouds, with a date tag
    day_sky(ctx, t, top=hexc("9FC8E8"), bot=hexc("E8F2FA"))
    k = k_(t, 0.2, d * 0.6)
    circle(ctx, 960, 620 - 200 * k, 120)
    fillstroke(ctx, GOLD, 9)
    for j in range(3):
        x = 560 + j * 400 + 40 * math.sin(t * 0.5 + j)
        for dx, r in ((-70, 70), (0, 100), (80, 75)):
            circle(ctx, x + dx, 760, r)
            rgba(ctx, WHITE)
            ctx.fill()
    counter(ctx, "AS OF DEC 2026", 960, 160, INK, 56, GOLD)


@shot("f9")
def f9(ctx, t, d):
    # +5.6%: a modest green arrow, honest size
    grad(ctx, hexc("EAF7EE"), hexc("CDEBD6"))
    k = k_(t, 0.2, d * 0.5)
    ctx.save()
    ctx.translate(760, 820)
    ctx.rotate(-0.5)
    rrect(ctx, 0, -30, 420 * k, 60, 20)
    fillstroke(ctx, MINT, 8)
    ctx.new_path()
    ctx.move_to(420 * k, -80)
    ctx.line_to(420 * k + 110, 0)
    ctx.line_to(420 * k, 80)
    ctx.close_path()
    fillstroke(ctx, MINT, 8)
    ctx.restore()
    big(ctx, t, "+5.6%", 1400, 420, 180, hexc("1E7A4A"), at=d * 0.4)
    label(ctx, "GRADUATE HIRING PLANS", 1400, 540, 52, INK, face="Bebas Neue", bold=False, shadow=False)
    BOSS.draw(ctx, t, 360, 1000, 1, "point", look=(1, -0.4), mouth="smile")


@shot("f10")
def f10(ctx, t, d):
    # unemployment for new grads dips to 5.2%: a line chart that dips at the end
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    pts = [5.4, 5.8, 5.9, 5.7, 5.7, 5.6, 5.2]
    x0, x1, y0, y1 = 360, 1500, 300, 800
    k = clamp(t / (d * 0.7))
    n = 1 + int(k * (len(pts) - 1))
    P = [(x0 + (x1 - x0) * i / (len(pts) - 1), y1 - (v - 4.8) / 1.4 * (y1 - y0)) for i, v in enumerate(pts)]
    line(ctx, [(x0, y1), (x1, y1)], 6, GREY)
    line(ctx, P[:n], 12, SKYB)
    for x, y in P[:n]:
        circle(ctx, x, y, 12)
        fillstroke(ctx, SKYB, 4)
    if n == len(pts):
        big(ctx, t, "5.2%", P[-1][0] + 10, P[-1][1] + 160, 120, MINT, at=d * 0.7)
    label(ctx, "UNEMPLOYMENT, RECENT GRADS", 930, 200, 60, WHITE, face="Bebas Neue", bold=False)
    label(ctx, "2 WEAK YEARS", 760, 900, 48, GREY, face="Bebas Neue", bold=False)


@shot("f11")
def f11(ctx, t, d):
    # most employers: not replacing beginners with AI... yet (the YET blinks)
    grad(ctx, hexc("FFF6E5"), hexc("FFE4C2"))
    MGR.draw(ctx, t, 520, 1000, 1, "talk", look=(1, -0.2), mouth="talk", talk=0.7)
    bubble(ctx, 1160, 380, 900, 280, WHITE, tail=-1)
    text(ctx, "We're not replacing", 1160, 360, INK, align="center", face="Fredoka", size=54)
    text(ctx, "beginners with AI.", 1160, 430, INK, align="center", face="Fredoka", size=54)
    if t > d * 0.6 and (t * 2.5) % 1 < 0.7:
        big(ctx, t, "YET.", 1300, 780, 160, CORAL, at=d * 0.6)
    bot(ctx, t, 1700, 980, 0.4, look=(-1, -0.6))


@shot("f12")
def f12(ctx, t, d):
    # narrower, steeper, the first rung very high
    day_sky(ctx, t, top=hexc("A6D8F5"), bot=hexc("FFEFD6"))
    ctx.rectangle(0, 960, W, 120)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    k = k_(t, 0.2, d * 0.6)
    w = 280 - 140 * k
    ladder(ctx, 1100, 40, 960, w, 10, int(3 * k + 0.5))
    ZOE.draw(ctx, t, 680, 970, 1, "arms_up", look=(1, -0.8), mouth="grit", brow="up")
    line(ctx, [(1300, 960), (1300, 640)], 6, CORAL)
    label(ctx, "TOO HIGH", 1460, 820, 60, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.6))


@shot("f13")
def f13(ctx, t, d):
    # where did the rung go? it floats away into the sky
    day_sky(ctx, t, top=hexc("8FC8F0"), bot=hexc("FFEFD6"))
    u = clamp(t / d)
    x, y = 960 + 300 * u, 760 - 520 * u
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(0.3 * math.sin(t * 2))
    line(ctx, [(-150, 0), (150, 0)], 26, hexc("8A5632"))
    ctx.restore()
    for k in range(3):
        circle(ctx, x - 60 + k * 60, y - 120, 40)
        fillstroke(ctx, (CORAL, GOLD, MINT)[k], 5)
        line(ctx, [(x - 60 + k * 60, y - 80), (x, y)], 3, INK)
    label(ctx, "WHERE DID IT GO?", 700, 900, 90, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.3))


# ======================================================================== G  the new first rung
@shot("g1")
def g1(ctx, t, d):
    # a treasure map of hints, not a recipe
    grad(ctx, hexc("F3E2BE"), hexc("E2C890"))
    card(ctx, 960, 560, 1300, 760, hexc("F7E8C4"), 20)
    path = [(420, 820), (620, 700), (760, 760), (960, 560), (1180, 620), (1380, 420)]
    k = clamp(t / (d * 0.8))
    n = 1 + int(k * (len(path) - 1))
    for (ax, ay), (bx, by) in zip(path[:n], path[1:n]):
        for j in range(6):
            u = j / 6
            circle(ctx, ax + (bx - ax) * u, ay + (by - ay) * u, 7)
            rgba(ctx, CORAL)
            ctx.fill()
    label(ctx, "HINTS", 1380, 360, 80, INK, face="Bebas Neue", bold=False, shadow=False)
    label(ctx, "NOT A RECIPE", 640, 300, 60, hexc("7A5A3A"), face="Bebas Neue", bold=False, shadow=False)
    chapter(ctx, t, d, 6, "THE NEW FIRST RUNG", MINT)


@shot("g2")
def g2(ctx, t, d):
    # job ads with an AI badge: about a third
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    for j in range(9):
        x, y = 520 + (j % 3) * 360, 280 + (j // 3) * 250
        card(ctx, x, y, 300, 200, WHITE, 18)
        line(ctx, [(x - 110, y - 40), (x + 80, y - 40)], 12, hexc("B9C6D8"))
        line(ctx, [(x - 110, y + 10), (x + 40, y + 10)], 9, hexc("CBD6E4"))
        if j % 3 == 1 and t > 0.3 + j * 0.1:
            counter(ctx, "AI SKILLS", x + 40, y + 60, INK, 34, MINT)
    big(ctx, t, "1 IN 3", 1640, 540, 130, MINT, at=d * 0.5)


@shot("g3")
def g3(ctx, t, d):
    # a toolbelt: the robot handed to the graduate as a tool
    day_sky(ctx, t)
    ctx.rectangle(0, 920, W, 160)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    LEO.draw(ctx, t, 760, 940, 1, "hold", look=(1, -0.3), mouth="grin")
    bot(ctx, t, 1180, 760 - 40 * k_(t, 0.3), 0.45, look=(-1, 0.2))
    label(ctx, "A TOOL, NOT A REPLACEMENT", 960, 160, 76, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("g4")
def g4(ctx, t, d):
    # three human cards: judgment, trust, showing up
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    for j, (s, col) in enumerate((("JUDGMENT", GOLD), ("TRUST", CORAL), ("SHOWING UP", MINT))):
        k = max(0.02, k_(t, 0.2 + j * d * 0.25, 0.35))
        x = 400 + j * 560
        ctx.save()
        ctx.translate(x, 540 + 8 * math.sin(t * 2 + j))
        ctx.scale(k, k)
        card(ctx, 0, 0, 440, 300, col, 30)
        text(ctx, s, 0, 24, INK, align="center", face="Bebas Neue", size=80, bold=False)
        ctx.restore()
    label(ctx, "WHAT AI IS WORST AT", 960, 200, 76, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("g4b")
def g4b(ctx, t, d):
    # Zoe calms an angry customer at the café counter
    with cam(ctx, t, d, 1.0, 1.1, (960, 560), (960, 540)):
        cafe(ctx, t, day=True)
        calm = clamp((t - d * 0.4) / (d * 0.4))
        cust = Char("man", seed=51, skin=hexc("D9A77F"), body=hexc("8E44AD"), hair=hexc("2A2A33"))
        cust.draw(ctx, t, 1260, 880, -1, "point" if calm < 0.5 else "idle", look=(-1, 0),
                  mouth="grit" if calm < 0.5 else "smile", brow="down" if calm < 0.5 else None)
        ZOE_BAR.draw(ctx, t, 760, 880, 1, "talk", look=(1, 0), mouth="talk", talk=0.5)
    label(ctx, "ONLY A PERSON", 960, 160, 76, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.6))


@shot("g4c")
def g4c(ctx, t, d):
    # a big red DECIDE button under a human hand, the robot steps back
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    circle(ctx, 960, 640, 170)
    fillstroke(ctx, CORAL, 12)
    label(ctx, "DECIDE", 960, 660, 70, WHITE, face="Bebas Neue", bold=False)
    hy = 300 + 120 * k_(t, 0.3, d * 0.5)
    line(ctx, [(960, -20), (960, hy)], 46, hexc("D9A77F"))
    circle(ctx, 960, hy, 40)
    fillstroke(ctx, hexc("D9A77F"), 8)
    bot(ctx, t, 1500 + 60 * k_(t, 0.2), 900, 0.5, look=(-1, -0.2))
    label(ctx, "WHEN SOMETHING GOES WRONG", 960, 960, 56, WHITE, face="Bebas Neue", bold=False)


@shot("g5")
def g5(ctx, t, d):
    # some graduates stop waiting: Leo turns away from the shut door
    grad(ctx, hexc("3A3560"), hexc("26233A"))
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, hexc("2B2440"))
    ctx.fill()
    door(ctx, 1500, 880, 260, 460, 0.0)
    walk(LEO, ctx, t, d, 1200, 600, 885, mouth="smirk")


@shot("g6")
def g6(ctx, t, d):
    # twice as likely to be a founder: a FOUNDER badge doubling
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    for j, (x, n) in enumerate(((620, 1), (1300, 2))):
        for k in range(n):
            mini(ctx, x - 60 * (n - 1) + 120 * k, 760, 2.0, GOLD, t=t, seed=k + j)
        label(ctx, ("2022", "NOW")[j], x, 900, 80, WHITE, face="Bebas Neue", bold=False)
    big(ctx, t, "x2 FOUNDERS", 960, 280, 150, GOLD, at=d * 0.4)
    label(ctx, "TOP ENGINEERING SCHOOLS", 960, 1010, 50, GREY, face="Bebas Neue", bold=False)


@shot("g7")
def g7(ctx, t, d):
    # building your own door out of boards
    day_sky(ctx, t, top=hexc("FFD9A8"), bot=hexc("FFF0D6"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    n = int(count(t, 0.1, d * 0.7, 0, 6))
    for k in range(n):
        rrect(ctx, 1180 + k * 46, 470, 40, 430, 6)
        fillstroke(ctx, hexc("B98F64"), 5)
    if n >= 6:
        glowc(ctx, 1320, 680, 260, GOLD, 0.35)
    LEO.draw(ctx, t, 860, 905, 1, "hold", look=(1, 0), mouth="grit", brow="down")
    label(ctx, "ALWAYS OPEN", 1320, 400, 60, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.7))


# ======================================================================== H  ending
@shot("h1")
def h1(ctx, t, d):
    with cam(ctx, t, d, 1.1, 1.0, (960, 540), (960, 560)):
        night_room(ctx, t, wall=hexc("3A3560"))
        zoe_desk(ctx, t, 760, 900, 1.0, mouth="flat", action="type", look=(1, 0.3))
    n = int(count(t, 0.2, d * 0.6, 127, 130))
    counter(ctx, f"APPLICATION #{n}", 1440, 210, WHITE, 64, CORAL)
    clock_card(ctx, "11:42 PM", 1440, 380)
    chapter(ctx, t, d, 7, "A FEW WEEKS LATER", GOLD)


@shot("h2")
def h2(ctx, t, d):
    # she stops; her finger leaves the send key; she looks up a name
    with cam(ctx, t, d, 1.2, 1.3, (900, 520), (880, 500)):
        night_room(ctx, t, wall=hexc("3A3560"))
        zoe_desk(ctx, t, 760, 900, 1.0, mouth="smirk", action="chin", look=(1, -0.2), brow="up")
    k = k_(t, d * 0.4, 0.5)
    card(ctx, 1460, 300, 520, 150, WHITE, 24, k)
    circle(ctx, 1270, 300, 44)
    fillstroke(ctx, MGR.skin, 5, k)
    text(ctx, "Hiring manager", 1500, 290, INK, a=k, align="center", face="Fredoka", size=40)
    text(ctx, "found", 1500, 340, MINT, a=k, align="center", face="Fredoka", size=36)


@shot("h3")
def h3(ctx, t, d):
    # the two-line note flies over the robot's head, straight to a person
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    u = clamp(t / (d * 0.85))
    x = 360 + 1240 * u
    y = 620 - 380 * math.sin(math.pi * u)
    bot(ctx, t, 960, 900, 0.8, look=(-1 + 2 * u, -1), angry=False)
    MGR.draw(ctx, t, 1640, 1000, -1, "read" if u > 0.95 else "idle", look=(-1, -0.2), mouth="smile")
    envelope(ctx, x, y, 0.9, 0.2 * math.sin(u * 6), WHITE, seal=GOLD)
    label(ctx, "2 LINES. TO A PERSON.", 760, 180, 80, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.2))
    ZOE_S.draw(ctx, t, 280, 1000, 1, "wave", look=(1, -0.3), mouth="smile")


@shot("h4")
def h4(ctx, t, d):
    # the next morning: a reply, then a coffee at the café
    with cam(ctx, t, d, 1.0, 1.08, (960, 560), (960, 540)):
        cafe(ctx, t, day=True)
        table(ctx, 960, 760, 300)
        for x, ch, f in ((760, ZOE, 1), (1160, MGR, -1)):
            chair(ctx, x, 900, f)
            ch.draw(ctx, t, x + 20 * f, 900, f, "talk", look=(f, 0), mouth="talk", talk=0.5, seat=True)
        for x in (900, 1020):
            rrect(ctx, x - 26, 700, 52, 56, 10)
            fillstroke(ctx, WHITE, 5)
            steam(ctx, t + x, x, 680, 0.6)
    card(ctx, 1500, 160, 440, 110, MINT, 22)
    label(ctx, "JUST A COFFEE", 1500, 185, 64, INK, face="Bebas Neue", bold=False, shadow=False)


@shot("h5")
def h5(ctx, t, d):
    # the first rung now: not a door, a hand reaching down
    day_sky(ctx, t, top=hexc("FFD9A8"), bot=hexc("FFF0D6"))
    ctx.rectangle(0, 960, W, 120)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    ladder(ctx, 1100, 40, 960, 240, 10, 3)
    MGR.draw(ctx, t, 1180, 700, -1, "reach", look=(-1, 0.6), mouth="smile")
    k = k_(t, 0.3, d * 0.5)
    ZOE.draw(ctx, t, 900 + 80 * k, 970, 1, "reach", look=(1, -0.8), mouth="grin", brow="up")
    label(ctx, "A PERSON", 520, 300, 110, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.5))


@shot("h6")
def h6(ctx, t, d):
    # show them the numbers: the LAZY headline gets covered by data cards
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    card(ctx, 960, 540, 1000, 180, PAPER, 18, 1 - 0.6 * k_(t, d * 0.75))
    text(ctx, "GEN Z IS LAZY", 960, 580, INK, align="center", face="Bebas Neue", size=110, bold=False)
    for j, (s, col, rot) in enumerate((("x2 APPLICATIONS", MINT, -0.1), ("-65% GRAD HIRING", CORAL, 0.08),
                                         ("-19% YOUNG, AI JOBS", GOLD, -0.04))):
        k = k_(t, 0.3 + j * d * 0.2, 0.3)
        if k <= 0:
            continue
        ctx.save()
        ctx.translate(960 + (j - 1) * 520, 300 + j * 230 - 300 * (1 - k))
        ctx.rotate(rot)
        card(ctx, 0, 0, 560, 140, col, 22)
        text(ctx, s, 0, 26, INK, align="center", face="Bebas Neue", size=70, bold=False)
        ctx.restore()


@shot("h7")
def h7(ctx, t, d):
    # the sawn-off ladder: a saw finishes the cut
    day_sky(ctx, t, top=hexc("A6D8F5"), bot=hexc("FFEFD6"))
    ctx.rectangle(0, 960, W, 120)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    ladder(ctx, 960, 40, 960, 280, 10, 3)
    sx = 960 + 200 * math.sin(t * 9) * (1 - k_(t, d * 0.6))
    ctx.save()
    ctx.translate(sx, 640)
    rrect(ctx, -180, -22, 360, 44, 6)
    fillstroke(ctx, hexc("C8CDD8"), 6)
    rrect(ctx, 180, -40, 90, 80, 20)
    fillstroke(ctx, CORAL, 6)
    ctx.restore()
    if t > d * 0.6:
        for k in range(3):
            line(ctx, [(820 + k * 140, 930), (860 + k * 140, 900)], 18, hexc("8A5632"))
    ZOE_S.draw(ctx, t, 420, 980, 1, "arms_up", look=(1, -0.6), mouth="open", brow="up")


@shot("h8")
def h8(ctx, t, d):
    # everyone still climbing anyway: a crowd boosts each other up to the high rung
    day_sky(ctx, t, top=hexc("FFC98A"), bot=hexc("FFEFD6"))
    ctx.rectangle(0, 960, W, 120)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    ladder(ctx, 1100, 40, 960, 280, 10, 3)
    k = k_(t, 0.2, d * 0.7)
    LEO.draw(ctx, t, 1040, 970, 1, "arms_up", look=(0, -1), mouth="grit", brow="down")
    ZOE.draw(ctx, t, 1060, 760 - 60 * k, 1, "reach", look=(1, -1), mouth="grin", brow="up")
    for j in range(4):
        (ZOE_S if j % 2 else LEO_S).draw(ctx, t + j, 380 + j * 130, 980, 1, "cheer", look=(1, -0.4), mouth="grin")
    label(ctx, "STILL CLIMBING", 520, 260, 110, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.5))


@shot("end")
def end(ctx, t, d):
    # end screen (YouTube end-screen elements sit on top): envelopes drift up, the name, the line
    grad(ctx, hexc("2E2A5C"), hexc("14122A"))
    for k in range(10):
        ph = ((t * 0.22 + k / 10) % 1)
        envelope(ctx, 150 + k * 180, 1120 - ph * 1260, 0.45, 0.3 * math.sin(k + t), WHITE, a=0.45 * (1 - ph))
    g = k_(t, 0.3, 0.8)
    label(ctx, "WHYFORIA", 960, 480, 220, WHITE, face="Bebas Neue", bold=False, a=g)
    label(ctx, "why the world works the way it does", 960, 570, 54, AMBER, a=k_(t, 0.9))


@shot("a10b")
def a10b(ctx, t, d):
    # the camera tilts down the ladder to the ground
    grad(ctx, hexc("FFD9A8"), hexc("C9A77F"))
    with cam(ctx, t, d, 1.0, 1.25, (960, 300), (960, 820)):
        day_sky(ctx, t, top=hexc("FFD9A8"), bot=hexc("FFF0D6"))
        ctx.rectangle(-200, 960, W + 400, 300)
        rgba(ctx, hexc("C9A77F"))
        ctx.fill()
        ladder(ctx, 760, -300, 960, 240, 14, 0, col=hexc("9A6A3A"))
        ZOE_S.draw(ctx, t, 1200, 970, -1, "point", look=(-1, 0.4), mouth="smile")
    label(ctx, "THE BOTTOM", 1500, 180, 100, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.5))


@shot("c4b")
def c4b(ctx, t, d):
    # a browser tab closes with a little x; NO REASON GIVEN
    grad(ctx, hexc("2B2F45"), hexc("1E2247"))
    k = k_(t, d * 0.35, 0.4)
    for j in range(3):
        x = 520 + j * 440
        closing = j == 1
        sx = 1 - (k if closing else 0)
        if sx <= 0.02:
            continue
        ctx.save()
        ctx.translate(x, 360)
        ctx.scale(sx, 1)
        rrect(ctx, -200, -50, 400, 100, 20)
        fillstroke(ctx, WHITE if closing else hexc("C8D2E4"), 7)
        text(ctx, "Application" if closing else "Job board", -160, 14, INK, face="Fredoka", size=38)
        circle(ctx, 160, 0, 22)
        fillstroke(ctx, CORAL if closing else GREY, 4)
        ctx.restore()
    label(ctx, "NO EXPLANATION", 960, 620, 90, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.45))
    label(ctx, "NO APPEAL", 960, 740, 90, CORAL, face="Bebas Neue", bold=False, a=k_(t, d * 0.65))


@shot("e5b")
def e5b(ctx, t, d):
    # letters flying into a dark well, no echo back
    grad(ctx, hexc("141734"), hexc("0B0D22"))
    ellipse(ctx, 960, 820, 360, 90)
    rgba(ctx, hexc("000000"))
    ctx.fill()
    ellipse(ctx, 960, 820, 360, 90)
    outline(ctx, 10)
    ctx.stroke()
    for k in range(6):
        u = (t * 0.5 + k / 6) % 1
        x = 300 + 660 * u
        y = 300 + 500 * u * u
        envelope(ctx, x, y, 0.8 * (1 - 0.6 * u), 0.5 * u, WHITE, a=1 - u * 0.7)
    label(ctx, "SILENCE", 1480, 420, 110, GREY, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))


@shot("f5b")
def f5b(ctx, t, d):
    # a queue outside in the snow: all young faces
    grad(ctx, hexc("3A4A6A"), hexc("1E2247"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("E8F0FA"))
    ctx.fill()
    door(ctx, 1640, 900, 220, 420, 0.0)
    for j in range(5):
        ch = (ZOE_S, LEO_S)[j % 2]
        ch.draw(ctx, t + j * 0.8, 1380 - j * 230, 960, 1, "cower" if j % 2 else "idle", look=(1, -0.1),
                mouth="grit" if j % 2 else "flat", fear=0.4)
    for k in range(28):
        x = (k * 71 + t * 20) % W
        y = (k * 37 + t * 80) % 900
        circle(ctx, x, y, 5)
        rgba(ctx, WHITE, 0.8)
        ctx.fill()
    label(ctx, "FIRST TIME IN", 560, 240, 90, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.45))


@shot("g7b")
def g7b(ctx, t, d):
    # NO PERMISSION NEEDED: a sign on the homemade door, Leo walks through it
    day_sky(ctx, t, top=hexc("FFC98A"), bot=hexc("FFF0D6"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    for k in range(6):
        rrect(ctx, 1180 + k * 46, 470, 40, 430, 6)
        fillstroke(ctx, hexc("B98F64"), 5)
    glowc(ctx, 1320, 680, 300, GOLD, 0.4)
    card(ctx, 1320, 400, 440, 90, INK, 18)
    label(ctx, "NO PERMISSION NEEDED", 1320, 418, 48, GOLD, face="Bebas Neue", bold=False, shadow=False)
    walk(LEO, ctx, t, d, 420, 960, 905, mouth="grin")


# ======================================================================== second designs (owner, 10 Dec 2026)
# Every cut is a new drawing: a line longer than one shot gets a second design, never a zoomed repeat.
def part0(lid):
    """Register fn as the FIRST piece of a line; the existing design moves to the second piece."""
    def deco(fn):
        old = SHOTS[(lid, 0)]
        SHOTS[(lid, 0)] = fn
        SHOTS[(lid, 1)] = old
        return fn
    return deco


def part1(lid):
    def deco(fn):
        SHOTS[(lid, 1)] = fn
        return fn
    return deco


@part1("a9")
def a9b(ctx, t, d):
    # the part nobody tells you: an eye at a lit keyhole
    grad(ctx, hexc("2B2440"), hexc("1A1530"))
    rrect(ctx, 560, 80, 800, 1000, 20)
    fillstroke(ctx, hexc("8A5632"), 10)
    glowc(ctx, 960, 520, 240, GOLD, 0.4 + 0.1 * math.sin(t * 3))
    circle(ctx, 960, 430, 80)
    rgba(ctx, hexc("FFE6A8"))
    ctx.fill()
    ctx.new_path()
    ctx.move_to(920, 470)
    ctx.line_to(1000, 470)
    ctx.line_to(1030, 680)
    ctx.line_to(890, 680)
    ctx.close_path()
    rgba(ctx, hexc("FFE6A8"))
    ctx.fill()
    ex = 960 + 14 * math.sin(t * 1.5)
    ellipse(ctx, ex, 430, 46, 30)
    fillstroke(ctx, WHITE, 5)
    circle(ctx, ex + 6 * math.sin(t * 2.3), 432, 16)
    rgba(ctx, INK)
    ctx.fill()
    label(ctx, "WHAT NOBODY SAYS", 960, 900, 70, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@part1("a10")
def a10c(ctx, t, d):
    # the half you can't see: a stage curtain, a shadow moving behind it
    grad(ctx, hexc("3A1E2E"), hexc("1E1020"))
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, hexc("2B1A22"))
    ctx.fill()
    spotlight(ctx, 960, 880, 500, col=CREAM, a=0.18)
    sx = 960 + 260 * math.sin(t * 0.9)
    ctx.save()
    ctx.translate(sx, 880)
    rrect(ctx, -60, -420, 120, 300, 60)
    rgba(ctx, hexc("000000"), 0.45)
    ctx.fill()
    circle(ctx, 0, -470, 70)
    ctx.fill()
    ctx.restore()
    for side in (-1, 1):
        for k in range(6):
            x = 960 + side * (120 + k * 140) + 10 * math.sin(t * 2 + k)
            rrect(ctx, x - 70, -20, 140, 920, 40)
            fillstroke(ctx, hexc("A0283C") if k % 2 else hexc("8A1E30"), 6)
    label(ctx, "THE HALF YOU CAN'T SEE", 960, 1000, 64, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.4))


@part1("b2")
def b2b(ctx, t, d):
    # fix the small bug: a bug crawls across Leo's screen, a ticket pops up
    with cam(ctx, t, d, 1.0, 1.06, (960, 560), (960, 540)):
        grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
        rrect(ctx, 520, 180, 880, 560, 30)
        fillstroke(ctx, hexc("2B2F45"), 10)
        rrect(ctx, 550, 210, 820, 500, 18)
        rgba(ctx, hexc("10202A"))
        ctx.fill()
        for j in range(8):
            line(ctx, [(600, 260 + j * 52), (600 + 120 + (j * 97) % 400, 260 + j * 52)], 10,
                 (MINT, SKYB, GOLD, CORAL)[j % 4])
        bx, by = 700 + 420 * clamp(t / d), 520 + 30 * math.sin(t * 6)
        ellipse(ctx, bx, by, 26, 18)
        fillstroke(ctx, CORAL, 4)
        for k in (-1, 1):
            for j in range(3):
                line(ctx, [(bx - 12 + j * 12, by + k * 14), (bx - 18 + j * 14, by + k * 30)], 4, INK)
        k = k_(t, d * 0.5, 0.4)
        card(ctx, 1240, 300, 300, 110, GOLD, 18, k)
        text(ctx, "TICKET #1", 1240, 322, INK, a=k, align="center", face="Bebas Neue", size=56, bold=False)
    LEO_S.draw(ctx, t, 300, 1060, 1, "type", look=(1, -0.2), mouth="grit", brow="down")


@part1("b3")
def b3b(ctx, t, d):
    # you learned by doing it: a mentor shows Leo at a whiteboard
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, WOOD2)
    ctx.fill()
    rrect(ctx, 620, 200, 700, 440, 16)
    fillstroke(ctx, WHITE, 10)
    k = clamp(t / (d * 0.8))
    pts = [(680 + 560 * u, 560 - 280 * u * u) for u in [i / 20 * k for i in range(21)]]
    line(ctx, pts, 10, SKYB)
    SEN.draw(ctx, t, 1480, 920, -1, "point", look=(-1, -0.2), mouth="talk", talk=0.6)
    LEO.draw(ctx, t, 400, 920, 1, "think", look=(1, -0.3), mouth="oh", brow="up")
    label(ctx, "LEARN BY DOING", 960, 120, 70, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.3))


@part1("b4")
def b4c(ctx, t, d):
    # a race: the robot crosses the finish line with all four papers before the clock moves
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    ctx.rectangle(0, 820, W, 260)
    rgba(ctx, hexc("3A4A7A"))
    ctx.fill()
    for k in range(12):
        rrect(ctx, 1600, 820 + k * 22, 40, 22, 0)
        rgba(ctx, WHITE if k % 2 else INK)
        ctx.fill()
    u = k_(t, 0.2, d * 0.4)
    bot(ctx, t, 300 + 1380 * u, 800, 0.6, look=(1, 0), arm=0.6)
    for j in range(4):
        paper(ctx, 260 + 1380 * u + j * 30, 470 - j * 20, 90, 110, 0.1 * j, 3)
    big(ctx, t, "0.8 SEC", 960, 300, 150, MINT, at=d * 0.55)


@part1("b4b")
def b4c2(ctx, t, d):
    # nobody needs a beginner: an empty trainee desk gathering dust
    grad(ctx, hexc("D9CDB8"), hexc("BFB09A"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("8A7A60"))
    ctx.fill()
    desk(ctx, 960, 660, 600, hexc("8A7A60"))
    chair(ctx, 960, 900, 1, hexc("6A5A44"))
    card(ctx, 960, 620, 260, 60, PAPER, 10)
    text(ctx, "TRAINEE", 960, 636, INK, align="center", face="Bebas Neue", size=40, bold=False)
    for k in range(30):
        x = (k * 61 + t * 15) % 900 + 510
        y = (k * 43 + t * 40) % 600 + 200
        circle(ctx, x, y, 3)
        rgba(ctx, WHITE, 0.5)
        ctx.fill()
    for j in range(5):
        line(ctx, [(660, 660), (660 + 60 * math.cos(j * 0.35), 660 - 60 * math.sin(j * 0.35 + 0.2))], 2, GREY)
    label(ctx, "EMPTY", 960, 300, 110, hexc("5A4A3A"), face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.4))


@part1("b5")
def b5b(ctx, t, d):
    # millions of paychecks: towers of paycheck stubs rising with a counter
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    n = count(t, 0.1, d * 0.7, 0, 1)
    for j in range(7):
        h = (180 + 60 * ((j * 3) % 5)) * n
        x = 300 + j * 220
        for k in range(int(h // 34)):
            rrect(ctx, x - 70, 900 - k * 34, 140, 28, 6)
            fillstroke(ctx, WHITE if k % 2 else hexc("D8F5E8"), 4)
    big(ctx, t, "MILLIONS", 960, 240, 160, MINT, at=d * 0.3)


@part1("b6")
def b6b(ctx, t, d):
    # coders and customer service, together on the AI side of a seesaw-like stage
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    rrect(ctx, 260, 820, 1400, 60, 20)
    fillstroke(ctx, MINT, 8)
    coder = Char("man", seed=61, skin=hexc("EAC6A0"), body=hexc("34495E"), hair=hexc("2A2A33"))
    agent = Char("woman", seed=62, skin=hexc("8A5A3C"), body=CORAL, hair=hexc("1F1B2E"))
    desk(ctx, 680, 600, 300)
    laptop(ctx, t, 690, 600, 0.8, facing=-1)
    coder.draw(ctx, t, 520, 820, 1, "type", look=(1, 0.3), mouth="flat", seat=True)
    agent.draw(ctx, t, 1280, 820, -1, "talk", look=(-1, 0), mouth="talk", talk=0.8, hp=True)
    label(ctx, "CODERS", 600, 960, 60, WHITE, face="Bebas Neue", bold=False)
    label(ctx, "CUSTOMER SERVICE", 1280, 960, 60, WHITE, face="Bebas Neue", bold=False)
    bot(ctx, t, 960, 360, 0.5, look=(0, 0.6))


@part0("b8")
def b8a(ctx, t, d):
    # since ChatGPT came out: a calendar page tears to NOV 2022, a chat bubble pops out of it
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    card(ctx, 760, 520, 520, 600, WHITE, 26)
    rrect(ctx, 500, 220, 520, 120, 26)
    rgba(ctx, CORAL)
    ctx.fill()
    text(ctx, "NOV", 760, 310, WHITE, align="center", face="Bebas Neue", size=90, bold=False)
    text(ctx, "2022", 760, 620, INK, align="center", face="Bebas Neue", size=200, bold=False)
    k = k_(t, d * 0.35, 0.5)
    if k > 0:
        ctx.save()
        ctx.translate(1340, 420)
        ctx.scale(max(0.02, k), max(0.02, k))
        bubble(ctx, 0, 0, 380, 220, MINT, tail=-1)
        for j in range(3):
            circle(ctx, -80 + j * 80, 0, 18 + 6 * math.sin(t * 6 + j))
            rgba(ctx, INK)
            ctx.fill()
        ctx.restore()


@part0("b10")
def b10a(ctx, t, d):
    # put together: two crowds slide into one group
    grad(ctx, hexc("1E2247"), hexc("2E2A5C"))
    k = k_(t, 0.2, d * 0.6)
    for side in (-1, 1):
        for j in range(9):
            x = 960 + side * (520 - 360 * k) + (j % 3 - 1) * 90
            y = 460 + (j // 3) * 150
            mini(ctx, x, y + 80, 1.1, SKYB if side < 0 else GOLD, t=t, seed=j + side)
    label(ctx, "PUT TOGETHER", 960, 180, 90, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@part1("b13")
def b13b(ctx, t, d):
    # fewer young people hired: a hiring funnel lets only two through
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    ctx.new_path()
    ctx.move_to(560, 200)
    ctx.line_to(1360, 200)
    ctx.line_to(1020, 640)
    ctx.line_to(1020, 760)
    ctx.line_to(900, 760)
    ctx.line_to(900, 640)
    ctx.close_path()
    fillstroke(ctx, hexc("BFE3FF"), 9)
    rnd = random.Random(13)
    for j in range(16):
        x = 640 + rnd.random() * 640
        y = 260 + rnd.random() * 120 + 6 * math.sin(t * 3 + j)
        mini(ctx, x, y + 60, 0.7, SKYB, t=t, seed=j)
    for j in range(2):
        u = ((t * 0.5 + j * 0.5) % 1)
        mini(ctx, 960, 780 + 220 * u, 0.9, MINT, t=t, seed=40 + j, mouth=1)
    label(ctx, "THAT'S IT", 1520, 860, 90, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.5))


@part0("b14")
def b14a(ctx, t, d):
    # no layoff headline, no protest: a blank front page and an empty protest sign
    grad(ctx, hexc("3A3560"), hexc("26233A"))
    ctx.save()
    ctx.translate(660, 520)
    ctx.rotate(-0.06 + 0.02 * math.sin(t))
    card(ctx, 0, 0, 620, 720, PAPER, 14)
    text(ctx, "THE DAILY", 0, -260, INK, align="center", face="Bebas Neue", size=80, bold=False)
    line(ctx, [(-260, -210), (260, -210)], 6, INK)
    rrect(ctx, -250, -170, 500, 90, 8)
    ctx.set_line_width(4)
    ctx.set_dash([18, 12])
    rgba(ctx, GREY)
    ctx.stroke()
    ctx.set_dash([])
    for j in range(7):
        line(ctx, [(-250, -30 + j * 50), (250 - (j % 3) * 60, -30 + j * 50)], 8, hexc("CFC8B8"))
    ctx.restore()
    sw = 0.08 * math.sin(t * 2)
    ctx.save()
    ctx.translate(1420, 880)
    ctx.rotate(sw)
    line(ctx, [(0, 0), (0, -560)], 16, hexc("8A5632"))
    card(ctx, 0, -620, 360, 220, WHITE, 14)
    ctx.restore()
    label(ctx, "NO HEADLINE. NO PROTEST.", 960, 1010, 60, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.5))


@part0("b15")
def b15a(ctx, t, d):
    # not just tech: a hospital, a shop, a bank, a factory light up one by one
    day_sky(ctx, t)
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    for j, (lab, col) in enumerate((("HOSPITAL", WHITE), ("SHOP", CORAL), ("BANK", hexc("C8CDD8")), ("FACTORY", GOLD))):
        x = 330 + j * 420
        h = 360 + 50 * (j % 2)
        rrect(ctx, x - 150, 880 - h, 300, h, 10)
        fillstroke(ctx, col, 8)
        lit = t > 0.3 + j * d * 0.18
        for r in range(3):
            for c_ in range(3):
                ctx.rectangle(x - 110 + c_ * 80, 880 - h + 40 + r * 90, 50, 50)
                rgba(ctx, GOLD if lit else hexc("5A6A9A"))
                ctx.fill()
        label(ctx, lab, x, 860 - h - 20, 48, INK, face="Bebas Neue", bold=False, shadow=False)


@part1("b18")
def b18b(ctx, t, d):
    # handed to beginners: the to-do cards slide off the iceberg into a robot's arms
    grad(ctx, hexc("1B2A4A"), hexc("0E1A30"))
    ctx.rectangle(0, 700, W, 380)
    rgba(ctx, hexc("12325A"))
    ctx.fill()
    bot(ctx, t, 1400, 840, 0.9, look=(-1, -0.4), arm=0.8)
    u = clamp(t / (d * 0.8))
    for j, s in enumerate(("COPY", "DRAFT", "BUG", "TICKET")):
        uu = clamp(u * 1.4 - j * 0.12)
        x = 500 + 860 * uu
        y = 380 + 240 * math.sin(math.pi * uu * 0.5) - 120 * math.sin(math.pi * uu)
        card(ctx, x, y, 170, 80, MINT, 14)
        text(ctx, s, x, y + 24, INK, align="center", face="Bebas Neue", size=48, bold=False)
    label(ctx, "WHAT BEGINNERS USED TO DO", 760, 160, 70, WHITE, face="Bebas Neue", bold=False)


@part0("c2")
def c2a(ctx, t, d):
    # most likely, software: the rejection traced back to a gear spinning inside a laptop
    grad(ctx, hexc("2B2F45"), hexc("1E2247"))
    laptop(ctx, t, 960, 760, 2.6, facing=1, screen=hexc("10202A"))
    ctx.save()
    ctx.translate(960, 520)
    ctx.rotate(t * 1.5)
    for k in range(8):
        ctx.save()
        ctx.rotate(k * TAU / 8)
        rrect(ctx, -22, -150, 44, 50, 8)
        fillstroke(ctx, MINT, 5)
        ctx.restore()
    circle(ctx, 0, 0, 110)
    fillstroke(ctx, MINT, 8)
    circle(ctx, 0, 0, 40)
    fillstroke(ctx, hexc("10202A"), 6)
    ctx.restore()
    label(ctx, "SOFTWARE", 960, 180, 110, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@part0("c5")
def c5a(ctx, t, d):
    # the recruiter's inbox: the unread counter races up
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    rrect(ctx, 260, 160, 1100, 700, 30)
    fillstroke(ctx, hexc("2B2F45"), 10)
    rrect(ctx, 290, 190, 1040, 640, 18)
    rgba(ctx, WHITE)
    ctx.fill()
    n = int(count(t, 0.2, d * 0.8, 120, 4812))
    text(ctx, "UNREAD", 810, 300, GREY, align="center", face="Bebas Neue", size=60, bold=False)
    text(ctx, f"{n:,}", 810, 520, CORAL, align="center", face="Bebas Neue", size=220, bold=False)
    for j in range(4):
        y = 600 + j * 50 - (t * 120) % 50
        line(ctx, [(360, y), (1260, y)], 12, hexc("E6EEF8"))
    MGR.draw(ctx, t, 1600, 1000, -1, "head_hands", look=(-1, 0), mouth="oh", brow="up")


@part0("c9")
def c9a(ctx, t, d):
    # even recruiters aren't sure: a recruiter eyes the robot sideways
    grad(ctx, hexc("FFF6E5"), hexc("FFE4C2"))
    ctx.rectangle(0, 920, W, 160)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    MGR.draw(ctx, t, 640, 940, 1, "chin", look=(1, -0.1), mouth="smirk", brow="down")
    bot(ctx, t, 1280, 820, 0.9, look=(-1, 0.2), talk=0.6)
    for j in range(3):
        label(ctx, "?", 900 + j * 70, 330 - j * 40 + 8 * math.sin(t * 3 + j), 90 - j * 10, CORAL,
              face="Bebas Neue", bold=False, shadow=False)


@part1("c11")
def c11b(ctx, t, d):
    # and round it goes: an envelope stuck in a hamster wheel
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    cx, cy, r = 960, 540, 320
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(t * 2.4)
    circle(ctx, 0, 0, r)
    ctx.set_line_width(16)
    rgba(ctx, GREY)
    ctx.stroke()
    for k in range(16):
        an = k * TAU / 16
        line(ctx, [(0, 0), (r * math.cos(an), r * math.sin(an))], 4, hexc("5A6A9A"))
    ctx.restore()
    line(ctx, [(cx, cy), (cx - 200, 1000)], 16, INK)
    line(ctx, [(cx, cy), (cx + 200, 1000)], 16, INK)
    envelope(ctx, cx, cy + r - 70, 1.0, 0.25 * math.sin(t * 6), WHITE)
    label(ctx, "ROUND AND ROUND", 960, 140, 80, WHITE, face="Bebas Neue", bold=False)


@part0("d1")
def d1a(ctx, t, d):
    # meet Leo: he walks in and waves
    day_sky(ctx, t, top=hexc("A6D8F5"), bot=hexc("FFF0D6"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    walk(LEO, ctx, t, d * 0.6, 1500, 1000, 905, mouth="grin") if t < d * 0.6 else \
        LEO.draw(ctx, t, 1000, 905, -1, "wave", look=(-1, -0.1), mouth="grin")
    label(ctx, "LEO", 560, 380, 160, CORAL, face="Bebas Neue", bold=False, a=k_(t, 0.3))
    label(ctx, "23", 560, 520, 110, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.4))


@part0("d2")
def d2a(ctx, t, d):
    # Leo opens the job listing on his phone; JUNIOR DEVELOPER glows
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    LEO.draw(ctx, t, 560, 1040, 1, "phone", look=(1, 0.3), mouth="smile", prop="phone", glow=SKYB)
    rrect(ctx, 1000, 140, 520, 860, 50)
    fillstroke(ctx, INK, 10)
    rrect(ctx, 1030, 190, 460, 760, 24)
    rgba(ctx, SCREEN)
    ctx.fill()
    for j in range(4):
        y = 260 + j * 170
        hl = j == 1
        card(ctx, 1260, y, 400, 130, MINT if hl else WHITE, 18)
        text(ctx, "JUNIOR DEVELOPER" if hl else "SENIOR ROLE", 1260, y + 16, INK, align="center",
             face="Bebas Neue", size=44, bold=False)
    circle(ctx, 1260, 430 + 6 * math.sin(t * 5), 26)
    ctx.set_line_width(6)
    rgba(ctx, CORAL, 0.7)
    ctx.stroke()


@part0("d5")
def d5a(ctx, t, d):
    # compared with 2019: calendar pages fly back to 2019
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    yr = 2026 - int(count(t, 0.2, d * 0.7, 0, 7))
    for j in range(3):
        a = 1 - 0.3 * j
        card(ctx, 960 + j * 30, 540 - j * 30, 560, 520, WHITE, 26, a)
    rrect(ctx, 680, 280, 560, 110, 26)
    rgba(ctx, SKYB)
    ctx.fill()
    text(ctx, "YEAR", 960, 360, WHITE, align="center", face="Bebas Neue", size=80, bold=False)
    text(ctx, str(yr), 960, 660, INK, align="center", face="Bebas Neue", size=220, bold=False)
    u = (t * 3) % 1
    ctx.save()
    ctx.translate(1260 + 300 * u, 400 - 200 * u)
    ctx.rotate(u * 2)
    card(ctx, 0, 0, 200, 180, WHITE, 14, 1 - u)
    ctx.restore()


@part0("d8d")
def d8d0(ctx, t, d):
    # Leo raises his hand to ask
    grad(ctx, hexc("F6E7D2"), hexc("EAD2B0"))
    with cam(ctx, t, d, 1.06, 1.0, (700, 560), (760, 560)):
        interview_room(ctx, t)
        chair(ctx, 600, 890, 1)
        LEO.draw(ctx, t, 640, 890, 1, "wave", look=(1, -0.2), mouth="talk", talk=0.6, seat=True, brow="up")
    card(ctx, 1500, 160, 520, 110, INK, 22)
    label(ctx, "THE OBVIOUS QUESTION", 1500, 184, 60, GOLD, face="Bebas Neue", bold=False, shadow=False)


@part0("d9")
def d9a(ctx, t, d):
    # one company: a single office tower switches off its junior floor
    day_sky(ctx, t, top=hexc("8FC8F0"), bot=hexc("E8F2FA"))
    ctx.rectangle(0, 920, W, 160)
    rgba(ctx, hexc("9AA8B8"))
    ctx.fill()
    rrect(ctx, 760, 160, 400, 760, 12)
    fillstroke(ctx, hexc("5C6A8A"), 9)
    off = t > d * 0.45
    for r in range(8):
        for c_ in range(3):
            y = 200 + r * 86
            junior = r >= 6
            ctx.rectangle(800 + c_ * 120, y, 80, 54)
            rgba(ctx, hexc("2B2F45") if (junior and off) else GOLD)
            ctx.fill()
    counter(ctx, "JUNIOR FLOORS: OFF" if off else "JUNIOR FLOORS", 1500, 760, WHITE, 52, CORAL if off else INK)
    label(ctx, "ONE COMPANY", 400, 300, 90, INK, face="Bebas Neue", bold=False, shadow=False)


@part0("d12")
def d12a(ctx, t, d):
    # so how is Gen Z reacting? Zoe and Leo at a crossroads sign
    day_sky(ctx, t, top=hexc("FFD9A8"), bot=hexc("FFF0D6"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("C9A77F"))
    ctx.fill()
    line(ctx, [(960, 900), (960, 330)], 20, hexc("8A5632"))
    for j, (s, dx, rot) in enumerate((("GIVE UP?", -1, -0.08), ("TRY HARDER?", 1, 0.06))):
        ctx.save()
        ctx.translate(960 + dx * 170, 380 + j * 120)
        ctx.rotate(rot + 0.02 * math.sin(t * 2 + j))
        card(ctx, 0, 0, 320, 90, PAPER, 10)
        text(ctx, s, 0, 18, INK, align="center", face="Bebas Neue", size=52, bold=False)
        ctx.restore()
    ZOE.draw(ctx, t, 420, 910, 1, "think", look=(1, -0.5), mouth="flat")
    LEO.draw(ctx, t, 1520, 910, -1, "chin", look=(-1, -0.5), mouth="flat")


@part0("e2")
def e2a(ctx, t, d):
    # the biggest job site for students: a campus building with a giant job board on its wall
    day_sky(ctx, t)
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    rrect(ctx, 460, 340, 1000, 560, 10)
    fillstroke(ctx, hexc("E8D3A8"), 9)
    ctx.new_path()
    ctx.move_to(420, 350)
    ctx.line_to(960, 140)
    ctx.line_to(1500, 350)
    ctx.close_path()
    fillstroke(ctx, hexc("C0392B"), 9)
    for j in range(5):
        rrect(ctx, 540 + j * 180, 460, 60, 380, 10)
        fillstroke(ctx, WHITE, 6)
    card(ctx, 960, 270, 360, 70, INK, 12)
    label(ctx, "JOB SITE FOR STUDENTS", 960, 285, 40, GOLD, face="Bebas Neue", bold=False, shadow=False)
    for j in range(4):
        walk((ZOE_S, LEO_S)[j % 2], ctx, t + j, d, 160 - j * 150, 400 - j * 150 + 300, 980, mouth="smile")


@part0("e6")
def e6a(ctx, t, d):
    # the job board shrinks: notes fall off a corkboard
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    rrect(ctx, 400, 160, 1120, 700, 20)
    fillstroke(ctx, hexc("C9A06A"), 12)
    for j in range(12):
        x, y = 520 + (j % 4) * 260, 280 + (j // 4) * 200
        falling = j in (2, 7)
        dy = 700 * clamp((t - d * 0.3 - j * 0.03) / 0.9) if falling else 0
        rot = 0.08 * math.sin(j) + (1.2 * dy / 700 if falling else 0)
        ctx.save()
        ctx.translate(x, y + dy)
        ctx.rotate(rot)
        card(ctx, 0, 0, 180, 140, (WHITE, GOLD, MINT, ROSE)[j % 4], 8)
        circle(ctx, 0, -60, 10)
        fillstroke(ctx, CORAL, 3)
        ctx.restore()
    label(ctx, "JOB POSTS", 960, 120, 70, INK, face="Bebas Neue", bold=False, shadow=False)


@part0("e11")
def e11a(ctx, t, d):
    # it's her: Zoe behind the counter, name tag on the apron
    with cam(ctx, t, d, 1.0, 1.08, (960, 560), (960, 520)):
        cafe(ctx, t, day=True)
        ZOE_BAR.draw(ctx, t, 1060, 880, -1, "wave", look=(-1, 0), mouth="grin")
        card(ctx, 1060, 640, 120, 50, WHITE, 8)
        text(ctx, "ZOE", 1060, 656, INK, align="center", face="Bebas Neue", size=36, bold=False)
    label(ctx, "IT'S HER", 520, 200, 110, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.4))


@part0("f3")
def f3a(ctx, t, d):
    # the whole market frozen: a city skyline under snow, a thermometer dropping
    grad(ctx, hexc("BFD8EE"), hexc("E6F0FA"))
    skyline(ctx, t, 880, 5, col=hexc("8AA0B8"), lit=0.1)
    ctx.rectangle(0, 880, W, 200)
    rgba(ctx, WHITE)
    ctx.fill()
    for k in range(40):
        x = (k * 53 + t * 25) % W
        y = (k * 97 + t * 70) % 880
        circle(ctx, x, y, 5)
        rgba(ctx, WHITE)
        ctx.fill()
    lv = 0.7 - 0.55 * k_(t, 0.2, d * 0.7)
    rrect(ctx, 1620, 180, 80, 520, 40)
    fillstroke(ctx, WHITE, 8)
    rrect(ctx, 1640, 200 + 480 * (1 - lv), 40, 480 * lv, 20)
    rgba(ctx, SKYB)
    ctx.fill()
    circle(ctx, 1660, 740, 70)
    fillstroke(ctx, SKYB, 8)
    label(ctx, "FROZEN", 760, 240, 160, hexc("1E3A5A"), face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.3))


@part0("f5b")
def f5ba(ctx, t, d):
    # who's waiting outside? a lit office window seen from the dark street, a ? on the glass
    grad(ctx, hexc("1E2247"), hexc("101330"))
    rrect(ctx, 560, 200, 800, 520, 20)
    fillstroke(ctx, hexc("FFE6A8"), 12)
    for j in range(3):
        x = 700 + j * 260
        rrect(ctx, x - 60, 480, 120, 160, 40)
        rgba(ctx, hexc("C8A870"))
        ctx.fill()
        circle(ctx, x, 440, 50)
        rgba(ctx, hexc("C8A870"))
        ctx.fill()
    line(ctx, [(960, 200), (960, 720)], 10, INK)
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("2B2F45"))
    ctx.fill()
    label(ctx, "?", 960, 1000, 180, WHITE, face="Bebas Neue", bold=False, a=0.5 + 0.5 * abs(math.sin(t * 2)))
    for k in range(20):
        x = (k * 97 + t * 30) % W
        y = (k * 41 + t * 80) % 1080
        circle(ctx, x, y, 4)
        rgba(ctx, WHITE, 0.7)
        ctx.fill()


@part0("f6")
def f6a(ctx, t, d):
    # remote work shut another door: Leo at his kitchen table, the office door closing far away
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, WOOD2)
    ctx.fill()
    table(ctx, 620, 760, 360)
    laptop(ctx, t, 640, 700, 0.9, facing=-1)
    LEO.draw(ctx, t, 420, 900, 1, "type", look=(1, 0.2), mouth="flat", seat=True)
    chair(ctx, 400, 900, 1)
    k = k_(t, d * 0.3, d * 0.5)
    rrect(ctx, 1220, 240, 460, 460, 20)
    fillstroke(ctx, hexc("D6ECFF"), 8)
    door(ctx, 1450, 640, 160, 300, 0.9 * (1 - k), sign="OFFICE", sign_col=GOLD)
    label(ctx, "REMOTE", 1450, 800, 70, INK, face="Bebas Neue", bold=False, shadow=False)


@part0("f7")
def f7a(ctx, t, d):
    # harder to give: a boss struggling to lift a heavy gift box labelled JUNIOR JOB
    grad(ctx, hexc("FFF0D6"), hexc("F4D9B0"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, WOOD2)
    ctx.fill()
    BOSS.draw(ctx, t, 760, 910, 1, "hold", look=(1, 0.3), mouth="grit", brow="down")
    lift = 12 * abs(math.sin(t * 3))
    rrect(ctx, 900, 640 - lift, 360, 270, 14)
    fillstroke(ctx, CORAL, 9)
    line(ctx, [(1080, 640 - lift), (1080, 910 - lift)], 22, GOLD)
    line(ctx, [(900, 775 - lift), (1260, 775 - lift)], 22, GOLD)
    card(ctx, 1080, 560 - lift, 300, 70, WHITE, 12)
    text(ctx, "JUNIOR JOB", 1080, 576 - lift, INK, align="center", face="Bebas Neue", size=44, bold=False)
    label(ctx, "HARD TO GIVE", 1500, 260, 90, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.4))


@part0("f7b")
def f7ba(ctx, t, d):
    # musical chairs: a gramophone plays, notes drift over a ring of chairs
    grad(ctx, hexc("3A2E5C"), hexc("26233A"))
    ctx.rectangle(0, 900, W, 180)
    rgba(ctx, hexc("2B2440"))
    ctx.fill()
    rrect(ctx, 220, 760, 260, 140, 14)
    fillstroke(ctx, hexc("8A5632"), 8)
    ctx.save()
    ctx.translate(380, 680)
    ctx.rotate(-0.4)
    ctx.new_path()
    ctx.move_to(0, 0)
    ctx.line_to(220, -120)
    ctx.line_to(220, 120)
    ctx.close_path()
    fillstroke(ctx, GOLD, 8)
    ctx.restore()
    for k in range(5):
        u = (t * 0.35 + k / 5) % 1
        x, y = 620 + 900 * u, 520 - 200 * math.sin(u * 6 + k)
        ellipse(ctx, x, y, 26, 20)
        rgba(ctx, WHITE, 1 - u)
        ctx.fill()
        line(ctx, [(x + 24, y), (x + 24, y - 80)], 8, WHITE)
    for j in range(5):
        an = j * TAU / 5 + t * 0.3
        chair(ctx, 1200 + 260 * math.cos(an), 900 + 40 * math.sin(an), 1 if math.cos(an) < 0 else -1, MINT)
    label(ctx, "MUSICAL CHAIRS", 960, 160, 90, WHITE, face="Bebas Neue", bold=False)


@part0("f10")
def f10a(ctx, t, d):
    # two weak years: two calendar blocks with drooping arrows
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    for j, yr in enumerate(("2024", "2025")):
        x = 640 + j * 640
        k = k_(t, 0.2 + j * 0.5, 0.4)
        card(ctx, x, 520, 440, 440, WHITE, 26, k)
        text(ctx, yr, x, 520, INK, a=k, align="center", face="Bebas Neue", size=150, bold=False)
        if k > 0.9:
            pts = [(x - 160 + 320 * u, 640 + 90 * u * u + 6 * math.sin(t * 3)) for u in [i / 10 for i in range(11)]]
            line(ctx, pts, 12, CORAL)
    label(ctx, "TWO WEAK YEARS", 960, 920, 80, WHITE, face="Bebas Neue", bold=False, a=k_(t, d * 0.5))


@part0("f11")
def f11a(ctx, t, d):
    # the survey says no: a clipboard with a ticked NO
    grad(ctx, hexc("EAF7EE"), hexc("CDEBD6"))
    ctx.save()
    ctx.translate(960, 560)
    ctx.rotate(0.04 * math.sin(t))
    card(ctx, 0, 0, 640, 780, WHITE, 24)
    rrect(ctx, -110, -420, 220, 70, 14)
    fillstroke(ctx, hexc("8A5632"), 6)
    text(ctx, "REPLACING BEGINNERS", 0, -270, INK, align="center", face="Bebas Neue", size=56, bold=False)
    text(ctx, "WITH AI?", 0, -200, INK, align="center", face="Bebas Neue", size=56, bold=False)
    for j, s in enumerate(("YES", "NO", "NOT SURE")):
        y = -80 + j * 130
        rrect(ctx, -230, y - 40, 80, 80, 12)
        fillstroke(ctx, WHITE, 6)
        text(ctx, s, -110, y + 24, INK, face="Bebas Neue", size=64, bold=False)
        if s == "NO" and t > d * 0.35:
            line(ctx, [(-218, y), (-196, y + 26), (-160, y - 34)], 12, MINT)
    ctx.restore()


@part0("f12")
def f12a(ctx, t, d):
    # the ladder isn't gone: it still stands in the field, a check mark glowing
    day_sky(ctx, t, top=hexc("8FD3FF"), bot=hexc("FFF6E5"))
    ctx.rectangle(0, 940, W, 140)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    ladder(ctx, 760, 120, 940, 260, 9, 0)
    k = k_(t, d * 0.3, 0.5)
    circle(ctx, 1360, 480, 150 * max(0.02, k))
    fillstroke(ctx, MINT, 10)
    if k > 0.5:
        line(ctx, [(1290, 480), (1340, 540), (1440, 410)], 20, WHITE)
    label(ctx, "STILL HERE", 1360, 760, 90, INK, face="Bebas Neue", bold=False, shadow=False, a=k)


@part0("f13")
def f13a(ctx, t, d):
    # the real question: Zoe looks up at a huge question mark in a spotlight
    grad(ctx, hexc("1E2247"), hexc("101330"))
    spotlight(ctx, 1200, 900, 420)
    label(ctx, "?", 1200, 700, 520, GOLD, face="Bebas Neue", bold=False, a=0.6 + 0.4 * math.sin(t * 2))
    ZOE.draw(ctx, t, 540, 1000, 1, "think", look=(1, -0.7), mouth="oh", brow="up")
    label(ctx, "THE REAL QUESTION", 600, 180, 80, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@part0("g4")
def g4a(ctx, t, d):
    # a scoreboard: AI vs HUMAN on the skills AI is worst at
    grad(ctx, hexc("1E2247"), hexc("2B2F45"))
    rrect(ctx, 460, 220, 1000, 600, 30)
    fillstroke(ctx, INK, 10)
    text(ctx, "AI", 780, 330, MINT, align="center", face="Bebas Neue", size=90, bold=False)
    text(ctx, "HUMAN", 1180, 330, GOLD, align="center", face="Bebas Neue", size=90, bold=False)
    line(ctx, [(980, 250), (980, 790)], 6, GREY)
    sc = int(count(t, 0.3, d * 0.6, 0, 3))
    text(ctx, "0", 780, 640, MINT, align="center", face="Bebas Neue", size=220, bold=False)
    text(ctx, str(sc), 1180, 640, GOLD, align="center", face="Bebas Neue", size=220, bold=False)
    bot(ctx, t, 300, 960, 0.45, look=(1, -0.4))
    ZOE_S.draw(ctx, t, 1640, 1040, -1, "cheer", look=(-1, -0.4), mouth="grin")


@part0("g4b")
def g4ba(ctx, t, d):
    # a perfect email: the robot types, a gold star pops
    grad(ctx, hexc("EAF4FF"), hexc("D2E6FA"))
    card(ctx, 700, 520, 760, 560, WHITE, 24)
    text(ctx, "Dear customer,", 400, 340, INK, face="Fredoka", size=44)
    n = int(count(t, 0.1, d * 0.6, 0, 5))
    for j in range(n):
        line(ctx, [(400, 410 + j * 60), (980 - (j % 2) * 120, 410 + j * 60)], 10, hexc("B9C6D8"))
    bot(ctx, t, 1420, 860, 0.9, look=(-1, 0.3), arm=0.4 + 0.3 * math.sin(t * 12))
    if t > d * 0.65:
        k = k_(t, d * 0.65, 0.3)
        ctx.save()
        ctx.translate(1060, 300)
        ctx.scale(max(0.02, k), max(0.02, k))
        ctx.new_path()
        for i in range(10):
            an = -math.pi / 2 + i * math.pi / 5
            rr = 90 if i % 2 == 0 else 38
            ctx.line_to(rr * math.cos(an), rr * math.sin(an))
        ctx.close_path()
        fillstroke(ctx, GOLD, 6)
        ctx.restore()
        label(ctx, "PERFECT", 1060, 460, 60, INK, face="Bebas Neue", bold=False, shadow=False)


@part1("g4c")
def g4cb(ctx, t, d):
    # people still can: three people around a table, one decides, the others nod
    with cam(ctx, t, d, 1.0, 1.06, (960, 560), (960, 540)):
        interview_room(ctx, t)
        for x, ch, f, act in ((560, LEO, 1, "talk"), (1380, MGR, -1, "point"), (960, ZOE, 1, "idle")):
            if ch is ZOE:
                ch.draw(ctx, t, 960, 900, 1, "think", look=(0, -0.1), mouth="smile")
                continue
            chair(ctx, x, 890, f)
            ch.draw(ctx, t, x + 20 * f, 890, f, act, look=(f, 0), mouth="talk" if act == "talk" else "smile",
                    talk=0.5, seat=True)
    label(ctx, "PEOPLE STILL CAN", 960, 1010, 70, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, d * 0.4))


@part0("h1")
def h1a(ctx, t, d):
    # a few weeks later: calendar pages flutter away
    grad(ctx, hexc("2E2A5C"), hexc("1E2247"))
    for k in range(6):
        u = clamp(t * 0.55 - k * 0.12)
        ctx.save()
        ctx.translate(960 + 700 * u * (1 if k % 2 else -1), 540 - 500 * u)
        ctx.rotate(u * 3 * (1 if k % 2 else -1))
        card(ctx, 0, 0, 420, 420, WHITE, 20, 1 - u * 0.8)
        text(ctx, str(10 + k * 4), 0, 60, INK, a=1 - u * 0.8, align="center", face="Bebas Neue", size=200, bold=False)
        ctx.restore()
    label(ctx, "A FEW WEEKS LATER", 960, 950, 90, WHITE, face="Bebas Neue", bold=False, a=k_(t, 0.3))


@part0("h5")
def h5a(ctx, t, d):
    # the first step now: the bottom rung becomes a reply envelope, glowing
    day_sky(ctx, t, top=hexc("FFD9A8"), bot=hexc("FFF0D6"))
    ctx.rectangle(0, 960, W, 120)
    rgba(ctx, hexc("7FB685"))
    ctx.fill()
    ladder(ctx, 960, 60, 960, 280, 9, 1)
    glowc(ctx, 960, 880, 220, GOLD, 0.45 + 0.1 * math.sin(t * 3))
    envelope(ctx, 960, 870, 1.5, 0.0, WHITE, seal=GOLD)
    label(ctx, "REPLY", 960, 760, 60, INK, face="Bebas Neue", bold=False, shadow=False, a=k_(t, 0.3))
    ZOE_S.draw(ctx, t, 640, 980, 1, "reach", look=(1, 0.2), mouth="grin")

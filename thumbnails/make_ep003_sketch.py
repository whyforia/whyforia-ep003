"""Ep. 003 (Gen Z and work in the AI era) — packaging sketches BEFORE the script
(rule from 9 Dec 2026: the topic only passes with a thumbnail that reads at phone size).
A = 2017 vs 2027 (same graduate, the handshake vs the AI desk)
B = REJECTED BY AI (one big face, a robot recruiter stamping the CV)
C = the ladder with the bottom rungs gone (career ladder metaphor)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "graphics", "motion"))
os.environ.setdefault("WHY_SCALE", "1")
import cairo
from engine import text, rrect
from kit02 import (INK, WHITE, CORAL, MINT, SKYB, GOLD, CREAM, AMBER, NIGHT, NIGHT2, DUSK, hexc, line, circle,
                   fillstroke, rgba, grad, glowc, Char)

OUT = os.path.join(os.path.dirname(__file__), "ep003")
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
T = 1.7

GRAD = Char("dan", seed=1, skin=hexc("D9A77F"), body=hexc("4D7CFE"), hair=hexc("2B1D2E"))
ZOE = Char("maya", seed=2, skin=hexc("F1C9A5"), body=hexc("2A9D8F"), hair=hexc("7A4528"), hair_style="pony")
LEO = Char("man", seed=3, skin=hexc("D9A77F"), body=hexc("E76F51"), hair=hexc("3B2416"), hair_style="side")
BOSS = Char("banker", seed=7, skin=hexc("EAC6A0"))


def canvas():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720)
    c = cairo.Context(s)
    c.scale(1280 / W, 1280 / W)
    return s, c


def stroke_text(c, s, x, y, size, col, align="center", ink=14):
    for k in range(16):
        a = k * math.pi / 8
        text(c, s, x + ink * math.cos(a), y + ink * math.sin(a), INK, align=align, face="Bebas Neue", size=size, bold=False)
    text(c, s, x, y, col, align=align, face="Bebas Neue", size=size, bold=False)


def big_char(c, ch, x, y, s, **kw):
    c.save(); c.translate(x, y); c.scale(s, s); ch.draw(c, T, 0, 0, **kw); c.restore()


def ai_bot(c, x, y, s=1.0, look=(0, 0), angry=False):
    """A friendly-scary office AI: rounded monitor head on a small body, screen face with two mint eyes."""
    c.save(); c.translate(x, y); c.scale(s, s)
    glowc(c, 0, -120, 260, MINT, 0.35)
    rrect(c, -70, 0, 140, 170, 30); fillstroke(c, hexc("3A3F5C"), 8)          # body
    line(c, [(-70, 40), (-130, 110)], 18, INK); line(c, [(70, 40), (130, 110)], 18, INK)
    rrect(c, -150, -230, 300, 220, 36); fillstroke(c, hexc("2B2F45"), 9)       # head
    rrect(c, -122, -204, 244, 168, 24); rgba(c, hexc("0E2A2A")); c.fill()       # screen
    for ex in (-55, 55):
        c.new_path(); c.save(); c.translate(ex + look[0] * 10, -125 + look[1] * 8); c.scale(1, 1.25 if not angry else 0.6)
        c.arc(0, 0, 24, 0, 2 * math.pi); c.restore(); rgba(c, MINT); c.fill()
    if angry:
        line(c, [(-85, -160), (-25, -145)], 9, MINT); line(c, [(85, -160), (25, -145)], 9, MINT)
    line(c, [(0, -230), (0, -275)], 8, INK); circle(c, 0, -285, 14); fillstroke(c, CORAL, 5)
    c.restore()


def desk(c, x, y, w=520):
    rrect(c, x - w / 2, y, w, 30, 8); fillstroke(c, hexc("8A5632"), 7)
    line(c, [(x - w / 2 + 30, y + 30), (x - w / 2 + 30, y + 200)], 14, INK)
    line(c, [(x + w / 2 - 30, y + 30), (x + w / 2 - 30, y + 200)], 14, INK)


def save(s, name):
    p = os.path.join(OUT, name); s.write_to_png(p); print("wrote", p); return p


paths = []

# A: 2017 vs 2027
s, c = canvas()
c.rectangle(0, 0, W / 2, H); c.set_source_rgb(*hexc("FFD98A")); c.fill()
c.rectangle(W / 2, 0, W / 2, H); c.set_source_rgb(*hexc("1E2247")); c.fill()
c.rectangle(0, 900, W / 2, 180); c.set_source_rgb(*hexc("E0A866")); c.fill()
c.rectangle(W / 2, 900, W / 2, 180); c.set_source_rgb(*hexc("2E2A5C")); c.fill()
big_char(c, GRAD, 330, 1070, 1.05, facing=1, action="point", look=(1, 0), mouth="grin", brow="up")
big_char(c, BOSS, 690, 1070, 1.0, facing=-1, action="point", look=(-1, 0), mouth="grin")
desk(c, 1500, 760, 440)
ai_bot(c, 1500, 590, 0.95, look=(-1, 0.2))
big_char(c, GRAD, 1110, 1070, 1.05, facing=1, action="idle", look=(1, -0.2), mouth="sad", brow="sad", fear=0.7)
line(c, [(W / 2, 0), (W / 2, H)], 14, INK)
stroke_text(c, "2017", 480, 230, 260, WHITE, ink=16)
stroke_text(c, "2027", 1440, 230, 260, CORAL, ink=16)
paths.append(save(s, "ep003_sketch_A_2017_vs_2027.png"))

# B: REJECTED BY AI
s, c = canvas()
grad(c, hexc("2E2A5C"), hexc("14122A"))
glowc(c, 1450, 420, 600, MINT, 0.25)
ai_bot(c, 1460, 620, 1.35, look=(-1, 0.4), angry=True)
# the CV in the robot's reach, stamped
c.save(); c.translate(1050, 640); c.rotate(-0.08)
rrect(c, -150, -200, 300, 400, 14); fillstroke(c, WHITE, 8)
for k in range(7):
    line(c, [(-110, -140 + k * 42), (90 - (k % 3) * 40, -140 + k * 42)], 9, hexc("B9B4C8"))
c.save(); c.rotate(-0.25)
rrect(c, -170, -50, 340, 110, 16); c.set_line_width(12); rgba(c, CORAL); c.stroke()
text(c, "REJECTED", 0, 40, CORAL, align="center", face="Bebas Neue", size=110, bold=False)
c.restore(); c.restore()
big_char(c, ZOE, 470, 1900, 2.6, facing=1, action="idle", look=(1, -0.1), mouth="open", brow="sad", fear=1.0)
stroke_text(c, "REJECTED BY AI", 960, 190, 200, WHITE, ink=16)
paths.append(save(s, "ep003_sketch_B_rejected_by_ai.png"))

# B2: same composition, a young man
def rejected(ch, name):
    s, c = canvas()
    grad(c, hexc("2E2A5C"), hexc("14122A"))
    glowc(c, 1450, 420, 600, MINT, 0.25)
    ai_bot(c, 1460, 620, 1.35, look=(-1, 0.4), angry=True)
    c.save(); c.translate(1050, 640); c.rotate(-0.08)
    rrect(c, -150, -200, 300, 400, 14); fillstroke(c, WHITE, 8)
    for k in range(7):
        line(c, [(-110, -140 + k * 42), (90 - (k % 3) * 40, -140 + k * 42)], 9, hexc("B9B4C8"))
    c.save(); c.rotate(-0.25)
    rrect(c, -170, -50, 340, 110, 16); c.set_line_width(12); rgba(c, CORAL); c.stroke()
    text(c, "REJECTED", 0, 40, CORAL, align="center", face="Bebas Neue", size=110, bold=False)
    c.restore(); c.restore()
    big_char(c, ch, 470, 1900, 2.6, facing=1, action="idle", look=(1, -0.1), mouth="open", brow="sad", fear=1.0)
    stroke_text(c, "REJECTED BY AI", 960, 190, 200, WHITE, ink=16)
    return save(s, name)


paths.append(rejected(LEO, "ep003_sketch_B2_rejected_by_ai_boy.png"))

# C: the career ladder with the bottom rungs gone
s, c = canvas()
grad(c, hexc("8FD3FF"), hexc("FFE9C7"))
c.rectangle(0, 940, W, 140); c.set_source_rgb(*hexc("7FB685")); c.fill()
lx0, lx1 = 1180, 1420
line(c, [(lx0, 40), (lx0, 940)], 22, hexc("8A5632")); line(c, [(lx1, 40), (lx1, 940)], 22, hexc("8A5632"))
for k in range(9):
    y = 80 + k * 95
    if y > 560:
        # missing rungs: broken stubs
        line(c, [(lx0, y), (lx0 + 30, y + 8)], 16, hexc("8A5632")); line(c, [(lx1, y), (lx1 - 30, y - 6)], 16, hexc("8A5632"))
        continue
    line(c, [(lx0, y), (lx1, y)], 18, hexc("8A5632"))
ai_bot(c, 1300, 520, 0.62, look=(-1, 0.6))
big_char(c, GRAD, 980, 1050, 1.15, facing=1, action="arms_up", look=(1, -1), mouth="open", brow="sad", fear=0.8)
stroke_text(c, "NO FIRST RUNG", 520, 300, 210, CORAL, ink=16)
paths.append(save(s, "ep003_sketch_C_ladder.png"))

prev = cairo.ImageSurface(cairo.FORMAT_RGB24, 4 * 640 + 50, 360 + 20 + 161)
q = cairo.Context(prev); q.set_source_rgb(0.95, 0.95, 0.95); q.paint()
for i, pth in enumerate(paths):
    im = cairo.ImageSurface.create_from_png(pth)
    q.save(); q.translate(10 + i * 650, 10); q.scale(0.5, 0.5); q.set_source_surface(im, 0, 0); q.paint(); q.restore()
    q.save(); q.translate(10 + i * 650, 380); q.scale(250 / 1280, 250 / 1280); q.set_source_surface(im, 0, 0); q.paint(); q.restore()
    q.set_source_rgb(0.9, 0.2, 0.3); q.select_font_face("Sans", 0, 1); q.set_font_size(30); q.move_to(290 + i * 650, 440); q.show_text(["A","B","B2","C"][i] if len(paths)==4 else "ABC"[i])
prev.write_to_png(os.path.join(OUT, "ep003_sketches_preview.png"))

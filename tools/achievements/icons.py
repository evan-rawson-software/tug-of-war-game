#!/usr/bin/env python3
"""Draws the achievements' pictures (docs/achievements.md) in the look of the relics' (docs/relic-icons.md): flat colour in hard steps, a black pen that is
heavier below and to the right, light from the upper left. Everything is drawn here, in code; nothing comes from anywhere else.
Each picture is a function below, on a field of 256 by 256. Godot turns the drawings into pixels (icons.gd beside this file), this shrinks them.
    python3 tools/achievements/icons.py [--ids A,B] [--sheet sheet.png]     writes godot/ui/achievements/<ID>.png and <ID>_locked.png (256 a side, as Steam asks)
"""
import argparse, json, math, pathlib, subprocess, tempfile
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "godot/ui/achievements"
INK = "#120d14"
GOLD, GOLD_L, GOLD_D = "#f2b21b", "#ffe680", "#b06a0c"
STEEL, STEEL_L, STEEL_D = "#aeb9cc", "#f1f5fb", "#66708a"
WOOD, WOOD_L, WOOD_D = "#a8622c", "#d58f4e", "#6d3a18"
RED, RED_L, RED_D = "#df2f2f", "#ff7a66", "#8e1426"
BLUE, BLUE_L, BLUE_D = "#2f78e0", "#86bdff", "#1a3f93"
GREEN, GREEN_L, GREEN_D = "#39a94a", "#8fe07a", "#1c6a3c"
PURPLE, PURPLE_L, PURPLE_D = "#8a45d6", "#c796ff", "#4f2190"
TEAL, TEAL_L, TEAL_D = "#1fa79a", "#7be8d6", "#0f5e62"
STONE, STONE_L, STONE_D = "#b9ad9c", "#e8dfd0", "#7b6f66"
WHITE = "#fffaf0"
ORANGE = "#f07a1e"


def f(d, fill, more=""):
    "a flat shape without a line"
    return f'<path d="{d}" fill="{fill}" {more}/>'


def p(d, fill, w=5):
    "a shape with the pen round it"
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def line(d, col=INK, w=5):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def heavy(*ds, w=13):
    "the thick outline behind an object, heavier below and to the right"
    out = ""
    for dx, dy in ((0, 0), (4, 5)):
        for d in ds:
            out += f'<path transform="translate({dx} {dy})" d="{d}" fill="{INK}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
    return out


def poly(pts, close=True):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ("Z" if close else "")


def circle(cx, cy, r, ry=None):
    ry = ry or r
    k = .5523
    return (f"M{cx - r:.1f} {cy:.1f}C{cx - r:.1f} {cy - ry * k:.1f} {cx - r * k:.1f} {cy - ry:.1f} {cx:.1f} {cy - ry:.1f}"
            f"C{cx + r * k:.1f} {cy - ry:.1f} {cx + r:.1f} {cy - ry * k:.1f} {cx + r:.1f} {cy:.1f}"
            f"C{cx + r:.1f} {cy + ry * k:.1f} {cx + r * k:.1f} {cy + ry:.1f} {cx:.1f} {cy + ry:.1f}"
            f"C{cx - r * k:.1f} {cy + ry:.1f} {cx - r:.1f} {cy + ry * k:.1f} {cx - r:.1f} {cy:.1f}Z")


def at(x, y, s=1.0, turn=0, body="", flip=1):
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({s * flip} {s})">{body}</g>'


def ray(a):
    return 128 + 260 * math.cos(math.radians(a)), 128 + 260 * math.sin(math.radians(a))


def rays(col, n=10, off=0, cx=128, cy=128):
    out = ""
    for i in range(n):
        a = off + 360 * i / n
        (x1, y1), (x2, y2) = ray(a), ray(a + 180 / n)
        out += f(poly([(cx, cy), (x1, y1), (x2, y2)]), col)
    return out


def spark(x, y, r, col=WHITE):
    k = r * .18
    d = poly([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k)])
    return p(d, col, 4)


def hatch(x, y, n, dx, dy, step=7, w=3.2):
    "a few pen strokes for a shaded side"
    return line("".join(f"M{x + i * step} {y}l{dx} {dy}" for i in range(n)), INK, w)


# ---------- grounds ----------
GROUNDS = {  # field, its lighter rays, its dark corner
    "blue": ("#2a63b8", "#3a7fd8", "#163a78"), "red": ("#b3262e", "#d4433c", "#6d1020"), "green": ("#2c8a4b", "#46a95c", "#14502f"),
    "purple": ("#6a35b0", "#8450cf", "#3a1a6e"), "teal": ("#17807f", "#26a29a", "#0b4a50"), "amber": ("#d98318", "#f0a432", "#8a460c"),
    "night": ("#1d2350", "#2c3673", "#0d1030"), "black": ("#3a2d3c", "#55404f", "#1b131f"), "sky": ("#4fa9dd", "#78c6ee", "#2670a8"),
}


def ground(name, off=6, n=9, cy=132):
    a, b, c = GROUNDS[name]
    return (f"M0 0H256V256H0Z", a), rays(b, n, off, 128, cy) + f("M256 96V256H70Q214 232 256 96Z", c) + hatch(150, 250, 4, 20, -20, 15, 3)


def frame():
    def ring(o, i, col):
        return f'<path fill-rule="evenodd" fill="{col}" d="M{o} {o}H{256 - o}V{256 - o}H{o}ZM{i} {i}V{256 - i}H{256 - i}V{i}Z"/>'
    light = f("M5 5H251L243 13H13V243L5 251Z", GOLD_L)
    return ring(0, 16, INK) + ring(4, 13, GOLD) + light


# ---------- things that come up more than once ----------
def heart(cx, cy, s):
    return (f"M{cx} {cy + 62 * s}C{cx - 34 * s} {cy + 36 * s} {cx - 66 * s} {cy + 10 * s} {cx - 66 * s} {cy - 20 * s}C{cx - 66 * s} {cy - 44 * s} {cx - 48 * s} {cy - 58 * s} {cx - 30 * s} {cy - 58 * s}"
            f"C{cx - 16 * s} {cy - 58 * s} {cx - 6 * s} {cy - 50 * s} {cx} {cy - 38 * s}C{cx + 6 * s} {cy - 50 * s} {cx + 16 * s} {cy - 58 * s} {cx + 30 * s} {cy - 58 * s}"
            f"C{cx + 48 * s} {cy - 58 * s} {cx + 66 * s} {cy - 44 * s} {cx + 66 * s} {cy - 20 * s}C{cx + 66 * s} {cy + 10 * s} {cx + 34 * s} {cy + 36 * s} {cx} {cy + 62 * s}Z")


def sword(col=STEEL, grip=WOOD):
    "point up, the middle of its guard at 0 0; 130 long"
    blade = "M-11 0V-82L0 -104L11 -82V0Z"
    return (heavy(blade, "M-30 -2H30V11H-30Z", "M-6 8H6V34H-6Z", circle(0, 40, 9), w=10) + p(blade, col, 4) + f("M-8 -3V-81L0 -98V-3Z", STEEL_L) + line("M0 -4V-84", INK, 3)
            + p("M-6 8H6V34H-6Z", grip, 4) + p("M-30 -2H30V11H-30Z", GOLD, 4) + f("M-27 1H27V4H-27Z", GOLD_L) + p(circle(0, 40, 9), GOLD, 4))


def flag(col, dark, light, w=70, h=46, pole=120):
    "its pole's foot at 0 0"
    cloth = f"M2 {-pole + 6}Q{w * .3} {-pole - 6} {w * .55} {-pole + 6}T{w} {-pole + 4}L{w - 16} {-pole + 6 + h / 2}L{w} {-pole + h + 4}Q{w * .8} {-pole + h + 14} {w * .5} {-pole + h + 6}T2 {-pole + h + 6}Z"
    return (heavy(cloth, f"M-5 0V{-pole}H5V0Z", w=9) + p(cloth, col, 4) + f(f"M4 {-pole + h - 8}Q{w * .3} {-pole + h - 16} {w * .5} {-pole + h - 8}T{w - 8} {-pole + h - 6}L{w - 4} {-pole + h + 3}Q{w * .8} {-pole + h + 11} {w * .5} {-pole + h + 4}T4 {-pole + h + 4}Z", dark)
            + f(f"M5 {-pole + 9}Q{w * .3} {-pole - 2} {w * .5} {-pole + 8}L{w * .5} {-pole + 14}Q{w * .3} {-pole + 5} 5 {-pole + 15}Z", light)
            + p(f"M-5 0V{-pole}H5V0Z", WOOD, 4) + p(f"M-8 {-pole}L0 {-pole - 16}L8 {-pole}Z", GOLD, 4))


def tower(body=STONE, light=STONE_L, dark=STONE_D, roof=None, door=True):
    "its foot's middle at 0 0, 100 wide at the top, 150 tall"
    sil = "M-38 0L-34 -96H-48V-140H-26V-126H-11V-140H11V-126H26V-140H48V-96H34L38 0Z"
    out = heavy(sil) + p(sil, body, 5) + f("M12 -96H31L35 -3H14Z", dark) + f("M-31 -93H-16L-20 -3H-35Z", light) + f("M-45 -137H-29V-123H-45ZM-8 -137H8V-131H-8Z", light) + f("M29 -137H45V-99H29Z", dark)
    out += line("M-48 -96H48", INK, 5)
    if door:
        out += p("M-13 0V-24Q-13 -38 0 -38T13 -24V0Z", INK, 3)
    out += p("M-5 -62V-74Q-5 -80 0 -80T5 -74V-62Z", INK, 3)
    return out


def crown(gem=RED):
    "its foot's middle at 0 0, 150 wide, 110 tall"
    sil = "M-66 0L-78 -76L-40 -44L0 -104L40 -44L78 -76L66 0Z"
    out = heavy(sil, circle(-78, -80, 10), circle(0, -108, 11), circle(78, -80, 10)) + p(sil, GOLD) + f("M-62 -22L-73 -66L-41 -38L0 -96V-22Z", GOLD_L) + f("M34 -22L41 -38L73 -66L62 -22Z", GOLD_D)
    out += p("M-68 -22H68L64 6H-64Z", GOLD) + f("M-64 -19H64L63 -12H-63Z", GOLD_L) + f("M20 -3H62L61 3H20Z", GOLD_D)
    for x, r in ((-78, 9), (78, 9)):
        out += p(circle(x, -80, r), GOLD_L, 4)
    out += p(circle(0, -108, 10), GOLD_L, 4)
    out += p("M0 -60L15 -40L0 -22L-15 -40Z", gem, 4) + f("M0 -55L-11 -40L0 -40Z", WHITE, 'fill-opacity=".8"')
    for x in (-42, 42):
        out += p(circle(x, -8, 6), gem, 3)
    return out


def shield(col, light, dark):
    "its middle at 0 0, 110 wide, 130 tall"
    sil = "M0 -66Q28 -50 56 -52Q60 24 0 68Q-60 24 -56 -52Q-28 -50 0 -66Z"
    inn = "M0 -50Q22 -38 43 -38Q44 18 0 51Q-44 18 -43 -38Q-22 -38 0 -50Z"
    return heavy(sil) + p(sil, GOLD) + f("M0 -61Q-28 -46 -52 -48Q-53 -10 -38 18L-34 12Q-46 -12 -45 -41Q-22 -41 0 -53Z", GOLD_L) + p(inn, col, 4) + f("M0 -47Q-22 -35 -40 -35Q-41 14 0 47Z", light) + f("M6 42Q42 12 40 -34L24 -37Q28 8 6 30Z", dark)


def coin(x, y, r=17, ry=13):
    return p(circle(x, y + 5, r, ry), GOLD_D, 4) + p(circle(x, y, r, ry), GOLD, 4) + line(f"M{x - r * .55:.1f} {y}Q{x} {y - ry * .7:.1f} {x + r * .4:.1f} {y - ry * .35:.1f}", GOLD_L, 4)


# ---------- the pictures ----------
def FIRST_STEP():
    boot = "M92 50L156 44L158 122Q160 134 176 138Q216 148 218 184V198H84L92 122Z"
    sole = "M78 194H222V216H140V206H118V216H78Z"
    o = heavy(boot, sole, "M82 42L164 32L168 66L86 74Z")
    o += p(boot, WOOD) + f("M97 78L118 76L112 190H91L97 124Z", WOOD_L) + f("M136 74H153L154 124Q157 138 176 143Q206 151 212 176V190H172Q176 160 140 148Z", WOOD_D)
    o += p("M90 96L160 90V106L89 112Z", WOOD_D, 4) + p("M116 92H134V112H116Z", GOLD, 4) + f("M121 97H129V107H121Z", WOOD_D) + p("M92 150L170 138L184 142L176 152L92 166Z", WOOD_D, 4) + p("M126 142H144V164H126Z", GOLD, 4) + f("M131 148H139V158H131Z", WOOD_D) + hatch(176, 186, 4, 8, -16, 9)
    o += p(sole, "#4a3b46") + f("M82 198H218V203H82Z", "#8b7a86")
    o += p("M82 42L164 32L168 66L86 74Z", GOLD) + f("M87 46L122 42L124 65L90 69Z", GOLD_L) + f("M148 38L160 36L163 62L150 64Z", GOLD_D)
    o += line("M30 120H64M24 146H60M34 172H62", WHITE, 7)
    o += p("M36 222Q46 204 62 212Q74 196 88 212Q96 218 92 226H40Q34 228 36 222Z", "#e9d9ba", 4)
    return "blue", o


def BEAT_ELITE():
    arm = "M92 236L98 158H164L172 236Z"
    hand = "M78 88Q78 72 94 72H170Q186 72 186 90V132Q186 160 158 162H104Q78 160 78 134Z"
    o = ""
    star = [(128 + (118 if i % 2 else 78) * math.cos(math.radians(i * 22.5 - 90)), 84 + (82 if i % 2 else 54) * math.sin(math.radians(i * 22.5 - 90))) for i in range(16)]
    o += p(poly(star), "#ffdf4a", 6) + f(poly([(128 + (x - 128) * .74, 84 + (y - 84) * .74) for x, y in star]), WHITE)
    o += heavy(arm, hand) + p(arm, STEEL) + f("M97 232L102 166H120L116 232Z", STEEL_L) + f("M146 166H159L166 232H150Z", STEEL_D)
    o += p("M84 160H178V182H84Z", GOLD) + f("M88 163H174V169H88Z", GOLD_L)
    o += p(hand, STEEL)
    for i in range(4):
        x = 78 + i * 27
        o += p(f"M{x} 84Q{x} 66 {x + 13.5} 66T{x + 27} 84V116Q{x + 27} 122 {x + 20} 122H{x + 7}Q{x} 122 {x} 116Z", STEEL, 5) + f(f"M{x + 4} 84Q{x + 4} 71 {x + 13} 71V94H{x + 4}Z", STEEL_L)
    o += p("M70 118Q68 104 82 104H128Q142 104 142 118T128 134H92Q72 134 70 118Z", STEEL) + f("M76 116Q76 109 84 109H128V115H84Z", STEEL_L) + f("M158 126H182V134Q180 154 160 157H146Q160 146 158 126Z", STEEL_D)
    return "red", o


def BONUS_4():
    o = ""
    for a, c in ((45, BLUE), (-45, GREEN), (135, PURPLE), (-135, RED)):
        x, y = 128 - 84 * math.sin(math.radians(a)) * -1, 128 + 84 * math.cos(math.radians(a)) * -1
        o += at(round(x, 1), round(y, 1), .92, a + 180, sword(grip=c))
    o += heavy(circle(128, 128, 30), w=10) + p(circle(128, 128, 30), GOLD) + f("M102 128A26 26 0 0 1 128 102V109A19 19 0 0 0 109 128Z", GOLD_L)
    o += line("M134 142V113L119 133H140", INK, 7)
    return "green", o


def BEAT_MIDBOSS():
    m = "M18 232L84 120L104 142L150 48L236 232Z"
    o = heavy(m) + p(m, "#6f7fa6") + f("M22 229L84 126L100 145L70 229Z", "#9fb0d6") + f("M104 148L148 58L142 120L120 168L132 229H78Z", "#9fb0d6") + f("M152 58L230 229H176L160 160L170 130Z", "#47527a")
    o += p("M150 48L122 106L136 100L146 114L158 98L178 108Z", WHITE, 4) + hatch(186, 224, 4, 8, -22, 10)
    o += line("M52 226Q96 214 82 196T122 172", "#ffe9a8", 9) + line("M122 172Q150 160 142 140T152 112", "#ffe9a8", 5)
    o += at(118, 174, .82, 0, flag(RED, RED_D, RED_L, 74, 48, 104))
    return "sky", o


def WIN_RUN():
    o = at(128, 196, 1.12, 0, crown())
    o += spark(52, 62, 20) + spark(208, 196, 16) + spark(204, 50, 13)
    return "red", o


def WIN_CHALLENGE():
    page = "M58 62H186V196H58Z"
    o = heavy(page, "M46 44H198V72H46Z", "M46 186H198V214H46Z") + p(page, "#f3e0b0") + f("M62 72H82V186H62Z", "#fff6da") + f("M166 72H182V186H166Z", "#cda66a")
    o += line("M84 94H132M84 112H124M84 130H118M84 166H110", "#7a5526", 6)
    o += p("M46 44H198V72H46Z", "#f3e0b0") + f("M50 47H194V54H50Z", "#fff6da") + p("M46 186H198V214H46Z", "#e3c68c") + f("M50 204H194V210H50Z", "#b98d4c")
    o += at(150, 120, .98, 212, sword(grip=RED))
    o += heavy(circle(88, 180, 20), w=8) + p(circle(88, 180, 20), RED) + f("M72 180A16 16 0 0 1 88 164V170A10 10 0 0 0 78 180Z", RED_L) + line("M81 180L86 186L96 173", WHITE, 5)
    return "purple", o


def UNIQUE():
    def egg(x, y, s, c, l, d):
        e = f"M{x} {y - 66 * s}C{x + 34 * s} {y - 66 * s} {x + 52 * s} {y - 14 * s} {x + 50 * s} {y + 14 * s}C{x + 48 * s} {y + 44 * s} {x + 26 * s} {y + 58 * s} {x} {y + 58 * s}C{x - 26 * s} {y + 58 * s} {x - 48 * s} {y + 44 * s} {x - 50 * s} {y + 14 * s}C{x - 52 * s} {y - 14 * s} {x - 34 * s} {y - 66 * s} {x} {y - 66 * s}Z"
        return (heavy(e) + p(e, c) + f(f"M{x + 46 * s} {y + 2 * s}C{x + 48 * s} {y + 40 * s} {x + 26 * s} {y + 54 * s} {x} {y + 54 * s}C{x - 14 * s} {y + 54 * s} {x - 26 * s} {y + 50 * s} {x - 34 * s} {y + 42 * s}C{x + 10 * s} {y + 46 * s} {x + 32 * s} {y + 24 * s} {x + 46 * s} {y + 2 * s}Z", d)
                + f(f"M{x - 38 * s} {y + 6 * s}C{x - 40 * s} {y - 22 * s} {x - 24 * s} {y - 54 * s} {x - 6 * s} {y - 56 * s}C{x - 22 * s} {y - 40 * s} {x - 28 * s} {y - 18 * s} {x - 26 * s} {y + 6 * s}Z", l))
    o = egg(58, 134, .82, "#d9d3cf", WHITE, "#9a8f96") + egg(200, 134, .82, "#d9d3cf", WHITE, "#9a8f96")
    o += egg(128, 132, 1.22, GOLD, GOLD_L, GOLD_D)
    o += line("M70 128Q128 158 186 128M69 152Q128 184 187 152", INK, 5)
    for x, y in ((84, 148), (106, 156), (128, 159), (150, 156), (172, 148)):
        o += p(f"M{x} {y - 9}L{x + 8} {y}L{x} {y + 9}L{x - 8} {y}Z", RED, 3)
    o += p("M14 214Q40 190 70 206Q98 186 128 202Q160 186 188 206Q218 190 244 214V250H14Z", "#c78d3a") + line("M34 222L62 210M70 232L104 212M118 226L150 208M160 234L196 212M204 228L228 212", "#f2c873", 6) + line("M52 234L80 218M138 236L170 216M96 236L120 222", WOOD_D, 5)
    o += spark(84, 46, 15) + spark(188, 52, 19)
    return "purple", o


def PERFECT_ROLL():
    o = heavy("M40 40H216V216H40Z") + p("M40 40H216V216H40Z", GOLD) + f("M44 44H212L196 60H60V196L44 212Z", GOLD_L) + f("M212 48V212H48L64 196H196V64Z", GOLD_D)
    o += p("M64 64H192V192H64Z", "#8fdcff")
    for i, c in enumerate(("#ff8f8f", "#ffc46b", "#fff07a", "#9bee8a", "#8fdcff", "#b9a2ff")):
        x = 66 + i * 34
        o += f'<g clip-path="url(#pic)">' + f(f"M{x - 24} 192L{x + 56} 64H{x + 90}L{x + 10} 192Z", c) + "</g>"
    o = '<clipPath id="pic"><path d="M66 66H190V190H66Z"/></clipPath>' + o
    o += p("M66 190V172Q92 158 128 168T190 166V190Z", GREEN, 4) + at(128, 180, .68, 0, tower("#dfe7f4", WHITE, "#8d9ab8"))
    for x, y in ((40, 40), (216, 40), (40, 216), (216, 216)):
        o += p(circle(x, y, 13), GOLD_L, 5)
    o += spark(192, 62, 24)
    return "teal", o


def BONUS_6():
    cols = [("#ff6a2a", "#ffc25a"), ("#7fd8ff", "#e2f8ff"), ("#8a55ff", "#cdb2ff"), ("#9a6a35", "#d8a765"), ("#3b2b58", "#7c66a8"), ("#ffe14a", "#fffbd0")]
    o = ""
    sil = []
    for i in range(6):
        a = math.radians(i * 60 - 90)
        def q(r, t):
            return 128 + r * math.cos(a + math.radians(t)), 128 + r * math.sin(a + math.radians(t))
        sil.append((poly([q(24, 0), q(66, -25), q(106, 0), q(66, 25)]), poly([q(24, 0), q(66, -25), q(106, 0)]), i))
    o += heavy(*[s[0] for s in sil])
    for d, half, i in sil:
        o += p(d, cols[i][0]) + f(half, cols[i][1]) + line(d, INK, 5)
    o += p(circle(128, 128, 22), GOLD) + f("M110 128A18 18 0 0 1 128 110V117A11 11 0 0 0 117 128Z", GOLD_L)
    o += line("M135 118Q120 116 120 131A9 9 0 1 0 129 124Q122 125 120 131", INK, 5)
    return "blue", o


def HERO_5():
    plume = "M120 70Q96 24 138 20Q204 14 222 76Q232 120 212 158Q206 108 170 88Q150 78 134 86Z"
    helm = "M66 120Q66 58 128 58T190 120V176L160 214H150L140 172H116L106 214H96L66 176Z"
    o = heavy(plume, helm) + p(plume, RED) + f("M128 66Q112 32 142 27Q176 24 196 48Q160 36 134 66Z", RED_L) + f("M150 76Q190 84 210 138Q222 100 210 70Q190 64 150 76Z", RED_D) + line("M150 62Q186 66 204 104M152 44Q190 46 212 84", INK, 4)
    o += p(helm, STEEL) + f("M71 120Q71 66 120 63V104H84V174L96 202V210L71 174Z", STEEL_L) + f("M150 64Q185 74 185 120V174L160 208H154L146 176H160L172 150V104H150Z", STEEL_D)
    o += p("M82 110H174V136L150 142L140 172H116L106 142L82 136Z", INK, 3)
    o += f("M90 116L116 124L112 133L92 130Z", "#59e6ff") + f("M166 116L140 124L144 133L164 130Z", "#59e6ff") + f("M96 119L110 123L108 128L97 126Z", WHITE) + f("M160 119L146 123L148 128L159 126Z", WHITE)
    o += p("M119 48H137V132L128 150L119 132Z", GOLD) + f("M122 51H128V142L122 130Z", GOLD_L) + hatch(162, 190, 3, 8, -16, 8)
    for i in range(5):
        x = 48 + i * 40
        y = 234 - 8 * math.sin(math.pi * i / 4)
        pts = [(x + (17 if k % 2 == 0 else 7.5) * math.cos(math.radians(k * 36 - 90)), y + (17 if k % 2 == 0 else 7.5) * math.sin(math.radians(k * 36 - 90))) for k in range(10)]
        o += p(poly(pts), GOLD_L, 5)
    return "amber", o


def MINE_5():
    cart = "M44 132H212L192 200H64Z"
    o = at(182, 104, 1.0, 38, heavy("M-6 -70H6V60H-6Z", "M-62 -44Q0 -92 62 -44L56 -36Q0 -66 -56 -36Z", w=10) + p("M-6 -70H6V60H-6Z", WOOD) + p("M-62 -44Q0 -92 62 -44L56 -36Q0 -66 -56 -36Z", STEEL) + f("M-56 -44Q-28 -66 0 -67V-61Q-28 -58 -54 -40Z", STEEL_L))
    heap = "M50 136L70 108L96 90L128 78L160 92L186 112L206 136Z"
    o += heavy(heap, cart, circle(88, 208, 20), circle(168, 208, 20)) + p(heap, GOLD_D)
    for x, y in ((128, 92), (100, 104), (156, 106), (76, 122), (128, 116), (180, 124), (104, 128), (154, 130)):
        o += coin(x, y)
    o += p(cart, "#7b6a72") + f("M50 136H206L204 146H53Z", "#c8b6bd") + f("M58 148H84L92 196H67Z", "#a5939b") + f("M168 148H201L188 196H160Z", "#4b3d47") + line("M100 148L104 198M156 148L152 198", INK, 5) + hatch(166, 192, 3, 8, -22, 9)
    for x in (72, 128, 184):
        o += p(circle(x, 141, 4), GOLD_L, 3)
    o += line("M20 231H236", "#d8c9c0", 8)
    for x in (88, 168):
        o += p(circle(x, 208, 20), STEEL_D) + p(circle(x, 208, 9), STEEL_L, 4)
    o += spark(70, 72, 17) + spark(132, 46, 12)
    return "black", o


def THREE_BUILDINGS():
    o = p("M16 214Q70 186 128 192T240 208V250H16Z", GREEN_D, 5) + f("M20 214Q74 191 128 196T180 200Q96 204 20 228Z", GREEN)
    o += at(62, 210, .82, 0, tower()) + at(194, 210, .82, 0, tower()) + at(128, 222, 1.24, 0, tower("#8fb4ea", "#d5e6ff", "#4a66a8"))
    return "amber", o


def WIDE_BASE():
    def house(x, y, s, wall, roof, light, dark):
        b = "M-26 0V-34H26V0Z"
        r = "M-36 -32L0 -68L36 -32Z"
        return at(x, y, s, 0, heavy(b, r, w=10) + p(b, wall, 5) + f("M8 -31H23V-3H8Z", "#b08a5c") + p(r, roof, 5) + f("M-28 -35L-1 -61L-10 -35Z", light) + f("M12 -35L1 -61L28 -35Z", dark) + p("M-16 0V-18H-4V0Z", INK, 3) + p("M6 -24H17V-13H6Z", "#ffe680", 3))
    o = p("M14 176Q128 130 242 176V250H14Z", "#77b452", 5)
    rows = [(54, 128, .8), (106, 116, .8), (158, 116, .8), (208, 128, .8), (36, 176, .96), (96, 168, .96), (160, 168, .96), (220, 176, .96), (66, 228, 1.14), (134, 224, 1.14), (202, 228, 1.14)]
    cols = [(RED, RED_L, RED_D), (BLUE, BLUE_L, BLUE_D), (PURPLE, PURPLE_L, PURPLE_D), (ORANGE, "#ffc07a", "#a24a0e"), (TEAL, TEAL_L, TEAL_D)]
    for i, (x, y, s) in enumerate(rows):
        c = cols[(i * 2 + i // 4) % 5]
        o += house(x, y, s, "#f0dcb4", *c)
    return "sky", o


def ONLY_FLYERS():
    def wing(flip):
        fs = ["M30 -34Q84 -96 112 -84Q108 -54 40 -8Z", "M30 -18Q98 -58 114 -40Q102 -14 38 6Z", "M28 0Q92 -20 104 0Q88 20 34 20Z", "M24 14Q76 12 84 32Q66 44 26 34Z"]
        b = heavy(*fs)
        for d in reversed(fs):
            b += p(d, WHITE)
        b += f("M44 -34Q82 -76 104 -78Q98 -60 46 -22Z", "#bcd6ee") + f("M48 -10Q92 -36 106 -34Q94 -18 46 0Z", "#bcd6ee") + f("M44 10Q84 -4 98 2Q82 14 44 16Z", "#bcd6ee")
        return at(128, 128, 1, 0, b, flip)
    o = p("M20 214Q20 196 40 196Q48 178 70 186Q92 170 108 190Q124 192 122 208Q120 218 108 218H34Q22 220 20 214Z", WHITE, 5) + p("M150 226Q152 210 168 210Q178 196 196 204Q218 200 222 216Q236 220 232 230H156Q148 232 150 226Z", WHITE, 5)
    o += wing(1) + wing(-1) + at(128, 130, .92, 0, shield(BLUE, BLUE_L, BLUE_D)) + at(128, 150, .58, 0, sword())
    return "sky", o


def FULL_HEALTH():
    h = heart(128, 142, 1.18)
    top = "M50 62H76V80H98V62H122V86Q118 104 98 104H74Q50 104 50 86Z"
    w = "M44 52H68V68H88V52H112V68H144V52H168V68H188V52H212V104H44Z"
    o = heavy(h, w) + p(h, RED) + f("M62 124C58 96 76 84 92 84C74 98 74 128 96 156C80 148 66 140 62 124Z", RED_L) + f("M128 208C164 180 198 152 200 120C206 110 200 96 192 90C196 130 160 170 116 198Z", RED_D)
    o += p(w, STONE) + f("M48 56H64V72H92V56H108V72H120V80H48Z", STONE_L) + f("M172 56H184V72H208V100H160V86H172Z", STONE_D) + line("M44 86H212M84 86V104M128 70V86M172 86V104", INK, 4)
    o += spark(72, 156, 22) + spark(198, 176, 15) + spark(214, 36, 14)
    return "green", o


def COMEBACK():
    h = heart(128, 158, 1.02)
    o = line("M128 16V98", INK, 10) + line("M128 16V98", "#f5e6c8", 5)
    o += heavy(h) + p(h, "#c42b39") + f("M72 150C66 122 80 106 98 104C84 120 84 146 102 170C86 164 76 160 72 150Z", RED_L) + f("M128 216C164 190 188 166 190 138C192 128 188 116 182 110C184 146 152 184 116 206Z", "#6f1024")
    o += p("M128 118L112 142L134 156L114 182L130 220L140 184L156 158L136 142L146 116L134 108Z", INK, 3)
    o += line("M94 128L110 122M92 140L106 136", "#f5e6c8", 5) + line("M100 190L118 196M152 176L166 170M150 146L170 138", "#f5e6c8", 6)
    o += p(circle(128, 100, 9), GOLD, 5) + line("M118 52L138 58M120 62L136 48", "#f5e6c8", 4)
    o += line("M46 92L62 104M38 130H56M212 92L196 104M220 130H202", WHITE, 6)
    return "black", o


def BEFORE_OVERTIME():
    o = heavy(circle(136, 142, 76), "M122 38H150V72H122Z", "M110 28H162V48H110Z", "M192 62L212 80L200 94L180 78Z")
    o += p("M122 38H150V72H122Z", GOLD_D) + p("M110 28H162V48H110Z", GOLD) + f("M114 31H158V37H114Z", GOLD_L) + p("M192 62L212 80L200 94L180 78Z", GOLD)
    o += p(circle(136, 142, 76), GOLD) + f("M64 142A72 72 0 0 1 136 70V80A62 62 0 0 0 74 142Z", GOLD_L) + f("M208 142A72 72 0 0 1 136 214V204A62 62 0 0 0 198 142Z", GOLD_D)
    o += p(circle(136, 142, 58), WHITE) + p("M136 142V88A54 54 0 0 1 188 128Z", "#58c862", 4)
    o += line("M136 92V100M136 184V192M86 142H94M178 142H186", INK, 7) + line("M136 142L176 116", INK, 9) + p(circle(136, 142, 9), RED, 5)
    o += line("M18 96H52M12 126H44M18 156H46M28 186H56", WHITE, 8)
    return "red", o


def GIANT_ALLY():
    head = "M48 226L40 150Q36 84 78 58Q128 34 178 58Q220 84 216 150L208 226Z"
    o = heavy(head) + p(head, "#9c9a8e") + f("M54 222L46 150Q44 94 82 66Q100 56 120 54Q74 92 78 150L84 222Z", "#cfccbc") + f("M168 60Q212 88 210 150L202 222H168Q196 150 168 60Z", "#67655f")
    o += p("M40 112Q30 70 66 52Q84 24 120 40Q150 20 176 46Q220 54 218 108Q200 84 178 96Q160 74 134 90Q110 70 90 94Q62 82 40 112Z", GREEN) + f("M50 92Q48 66 76 60Q92 36 120 50Q88 62 84 82Q62 74 50 92Z", GREEN_L) + f("M180 56Q208 66 211 90Q196 78 180 86Q166 68 150 74Q172 70 180 56Z", GREEN_D)
    o += p("M66 126L112 120L116 134L68 138Z", "#67655f", 4) + p("M190 126L144 120L140 134L188 138Z", "#67655f", 4)
    o += line("M76 156Q92 168 108 156", INK, 8)
    o += p(circle(164, 156, 19, 16), "#ffe680") + p(circle(166, 156, 8), INK, 2) + f(circle(169, 152, 3), WHITE)
    o += p("M118 144H138L146 180L128 188L110 180Z", "#b8b5a6", 5) + line("M88 200Q128 226 172 198", INK, 8) + line("M84 194L92 206M176 192L168 204", INK, 6)
    o += line("M62 172L74 180L66 194M190 176L196 192", INK, 4) + hatch(178, 218, 3, 6, -18, 8)
    return "teal", o


def MANY_FACTIONS():
    L = "M62 180Q40 130 60 108Q36 100 30 130Q14 76 62 66Q104 62 112 120L112 180Z"
    R = "M194 180Q216 130 196 108Q220 100 226 130Q242 76 194 66Q152 62 144 120L144 180Z"
    M = "M88 180Q88 90 128 44Q168 90 168 180Z"
    band = "M52 172H204V204H52Z"
    o = heavy(L, R, M, band, circle(30, 136, 13), circle(226, 136, 13), circle(128, 38, 13))
    o += p(L, PURPLE) + f("M44 90Q50 74 72 72Q96 74 104 110Q84 78 44 90Z", PURPLE_L) + p(R, GREEN) + f("M210 92Q204 76 184 72Q160 74 152 112Q172 80 210 92Z", GREEN_L)
    o += p(M, RED) + f("M93 176Q94 98 126 54V176Z", "#ffd23e") + line("M128 50V176", INK, 4)
    for x, y in ((110, 150), (112, 116)):
        o += p(f"M{x} {y - 11}L{x + 8} {y}L{x} {y + 11}L{x - 8} {y}Z", RED, 3)
    for x, y in ((146, 150), (144, 116)):
        o += p(f"M{x} {y - 11}L{x + 8} {y}L{x} {y + 11}L{x - 8} {y}Z", "#ffd23e", 3)
    o += p(band, BLUE) + f("M56 176H200V182H56Z", BLUE_L)
    for i in range(6):
        x = 64 + i * 25.6
        o += p(f"M{x - 12} 204L{x} 228L{x + 12} 204Z", [ORANGE, TEAL, "#ffd23e", RED, GREEN, PURPLE][i], 5)
    for x, y in ((30, 136), (226, 136), (128, 38)):
        o += p(circle(x, y, 13), GOLD) + f(circle(x - 4, y - 4, 4), GOLD_L) + line(f"M{x} {y + 3}V{y + 11}", INK, 3)
    return "amber", o


def NO_TOWER_UPGRADE():
    w = "M70 226V86H54V38H88V56H110V38H146V56H168V38H202V86H186V226Z"
    o = heavy(w) + p(w, STONE) + f("M75 222V90H100V222Z", STONE_L) + f("M58 42H84V60H106V82H58Z", STONE_L) + f("M158 90H182V222H158Z", STONE_D) + f("M172 42H198V82H172Z", STONE_D)
    o += line("M54 86H202", INK, 6)
    o += line("M74 112H116M140 112H182M100 90V112M92 112V136M160 112V136M74 136H108M148 136H182M74 164H104M152 164H182M90 136V164M168 136V164M74 192H104M152 192H182M92 164V192M164 164V192M84 192V222M172 192V222", INK, 4)
    o += p("M106 226V178Q106 156 128 156T150 178V226Z", INK, 4) + p("M110 224V180Q112 162 126 160V224Z", WOOD, 3) + line("M118 166V222", INK, 3)
    o += p("M118 104H138V134H118Z", INK, 3)
    o += line("M20 226H236", INK, 8)
    return "blue", o


def FLAWLESS():
    t = "M76 62H180L228 112L128 224L28 112Z"
    o = heavy(t) + p(t, "#a6e9ff") + f("M78 66H104L84 108H36Z", WHITE) + f("M108 66H148L168 108H88Z", "#d9f7ff") + f("M152 66H178L220 108H172Z", "#7fd0f2")
    o += f("M36 115H84L122 212Z", "#d9f7ff") + f("M90 115H166L128 214Z", "#8fdcff") + f("M172 115H220L134 212Z", "#4f9fd6")
    o += line("M28 112H228M76 62L86 112L128 224L170 112L180 62M106 62L86 112M150 62L170 112", INK, 4)
    o += spark(70, 52, 24) + spark(206, 176, 20) + spark(52, 190, 13) + line("M128 20V40M186 28L178 44", WHITE, 7)
    return "purple", o


def FACTIONS_5():
    cols = [(GREEN, GREEN_D, GREEN_L), (BLUE, BLUE_D, BLUE_L), (RED, RED_D, RED_L), ("#ffcf33", "#c07c10", "#fff3a8"), (PURPLE, PURPLE_D, PURPLE_L)]
    o = ""
    for i, x, y, t, pole in ((0, 100, 226, -40, 104), (4, 156, 226, 40, 104), (1, 112, 226, -20, 138), (3, 144, 226, 20, 138), (2, 128, 226, 0, 172)):
        o += at(x, y, 1, t, flag(*cols[i], 56, 38, pole), -1 if i < 2 else 1)
    o += heavy("M88 198H168V236H88Z", w=10) + p("M88 198H168V236H88Z", GOLD) + f("M92 202H164V209H92Z", GOLD_L) + f("M134 222H164V232H134Z", GOLD_D)
    return "teal", at(20, 32, .845, 0, o)


def COMMANDERS_3():
    def arrow(turn):
        d = "M34 118A95 95 0 0 1 190 53L204 38L214 92L160 86L174 70A71 71 0 0 0 58 120Z"
        return f'<g transform="rotate({turn} 128 128)">' + heavy(d, w=10) + p(d, GOLD) + f("M40 113A90 90 0 0 1 186 58L181 63A82 82 0 0 0 50 115Z", GOLD_L) + "</g>"
    o = arrow(0) + arrow(180)
    hat = "M58 164Q60 100 128 92Q196 100 198 164Q164 140 128 142T58 164Z"
    o += heavy(hat, "M138 100Q146 58 182 62Q176 92 152 110Z") + p("M138 100Q146 58 182 62Q176 92 152 110Z", RED) + f("M145 95Q153 67 175 67Q160 80 152 99Z", RED_L)
    o += p(hat, BLUE_D) + f("M65 152Q70 110 122 99Q90 116 84 144Z", BLUE_L) + line("M60 163Q92 140 128 142T196 163", GOLD, 10) + line("M62 161Q92 139 128 140T194 161", GOLD_L, 3)
    o += p(circle(128, 122, 15), GOLD, 5) + p(circle(128, 122, 6), RED, 3)
    return "green", o


def COMMANDERS_ALL():
    rib = "M78 18H178L156 112H100Z"
    o = heavy(rib) + p(rib, RED) + f("M100 18H118L122 112H108Z", WHITE) + f("M138 18H156L148 112H134Z", WHITE) + f("M160 20H174L154 108H150Z", RED_D)
    big = [(128 + (88 if k % 2 == 0 else 46) * math.cos(math.radians(k * 22.5 - 90)), 156 + (88 if k % 2 == 0 else 46) * math.sin(math.radians(k * 22.5 - 90))) for k in range(16)]
    o += heavy(poly(big)) + p(poly(big), GOLD)
    for k in range(0, 16, 2):
        a, b, c = big[k], big[(k + 1) % 16], big[k - 1]
        o += f(poly([(128, 156), a, c]), GOLD_L if k in (0, 10, 12, 14) else GOLD_D) + f(poly([(128, 156), a, b]), GOLD if k in (0, 10, 12, 14) else GOLD)
    o += line(poly(big), INK, 5)
    o += p(circle(128, 156, 36), BLUE) + f("M96 156A32 32 0 0 1 128 124V132A24 24 0 0 0 104 156Z", BLUE_L) + at(128, 172, .34, 0, crown())
    return "black", o


def TIER_1():
    o = p("M14 206Q70 186 128 196T242 204V250H14Z", "#5b2f1a", 5)
    def stake(x, y, h, turn):
        d = f"M-19 0V{-h + 34}L0 {-h}L19 {-h + 34}V0Z"
        return at(x, y, 1, turn, heavy(d) + p(d, WOOD) + f(f"M-16 0V{-h + 35}L-1 {-h + 8}L-4 0Z", WOOD_L) + f(f"M8 0V{-h + 30}L16 {-h + 38}V0Z", WOOD_D) + f(f"M0 {-h + 5}L-15 {-h + 33}H15Z", "#f2d09a") + line(f"M-18 {-h + 34}H18", INK, 4) + line(f"M2 {-h + 60}V{-h + 84}M-4 {-h + 96}V{-h + 112}", INK, 4))
    o += stake(46, 216, 128, -16) + stake(210, 216, 128, 16) + stake(88, 220, 160, -7) + stake(168, 220, 160, 7) + stake(128, 226, 196, 0)
    o += heavy("M36 168L220 158L222 180L38 190Z", w=8) + p("M36 168L220 158L222 180L38 190Z", "#d8b27a") + line("M58 168L66 188M104 165L112 186M150 162L158 183M196 160L204 180", WOOD_D, 6)
    o += line("M128 22V8M100 34L92 20M156 34L164 20", "#ffdf4a", 7)
    return "red", o


def TIER_5():
    o = heavy(circle(128, 168, 72)) + p(circle(128, 168, 72), BLUE) + f("M60 168A68 68 0 0 1 128 100V110A56 56 0 0 0 72 168Z", BLUE_L) + f("M192 148A68 68 0 0 1 84 218Q170 216 192 148Z", BLUE_D)
    o += p("M84 122Q100 104 128 102Q140 112 126 124Q134 138 114 146Q112 166 96 160Q74 160 72 142Z", "#58c862", 4) + p("M146 150Q170 138 188 150Q196 172 182 194Q166 206 160 188Q140 176 146 150Z", "#58c862", 4) + p("M92 186Q112 180 120 196Q122 214 108 222Q90 212 86 200Z", "#58c862", 4)
    o += at(128, 104, .92, 0, flag("#ffcf33", "#c07c10", "#fff3a8", 84, 52, 88))
    o += spark(48, 70, 17) + spark(214, 96, 12) + spark(40, 226, 11) + spark(218, 226, 14)
    return "night", o


def LOOP_2():
    o = heavy(circle(128, 150, 102, 62), w=12) + p(circle(128, 150, 102, 62), "#d9b27a") + f("M32 142Q44 100 128 92V100Q56 108 42 148Z", "#f5dcae") + f("M224 158Q212 200 128 208V198Q200 192 212 154Z", "#96683a")
    o += p(circle(128, 148, 62, 33), GREEN) + f("M72 146Q80 122 128 119V126Q90 128 80 150Z", GREEN_L)
    for a in range(0, 360, 30):
        r = math.radians(a)
        o += line(f"M{128 + 79 * math.cos(r):.1f} {150 + 46 * math.sin(r):.1f}L{128 + 79 * math.cos(r + .2):.1f} {150 + 46 * math.sin(r + .2):.1f}", WHITE, 5)
    o += at(128, 158, .58, 0, tower())
    o += at(206, 156, .78, 0, flag(RED, RED_D, RED_L, 56, 40, 112))
    d = "M44 70A96 60 0 0 1 150 38L146 24L184 44L154 66L151 53A78 50 0 0 0 58 80Z"
    o += heavy(d, w=9) + p(d, GOLD) + f("M50 69A90 56 0 0 1 148 43L149 47A84 54 0 0 0 54 74Z", GOLD_L)
    return "sky", o


def LOOP_4():
    d = "M128 128C108 96 88 78 64 78A50 50 0 0 0 64 178C88 178 108 160 128 128C148 96 168 78 192 78A50 50 0 0 1 192 178C168 178 148 160 128 128Z"
    o = "".join(f(circle(x, y, r), WHITE) for x, y, r in ((40, 44, 3), (92, 32, 2), (150, 48, 3), (206, 34, 2.5), (226, 62, 2), (30, 216, 2.5), (84, 226, 3), (176, 220, 2), (222, 204, 3), (128, 78, 2)))
    o += f'<path transform="translate(4 6)" d="{d}" fill="none" stroke="{INK}" stroke-width="48" stroke-linejoin="round"/>'
    o += line(d, INK, 44) + line(d, GOLD, 33) + line(d, "#6c5a74", 20)
    o += f'<path d="{d}" fill="none" stroke="{WHITE}" stroke-width="4" stroke-dasharray="13 11"/>'
    o += line("M20 128A44 44 0 0 1 64 64", GOLD_L, 5) + line("M150 84A62 62 0 0 1 192 64", GOLD_L, 5)
    o += spark(64, 34, 14) + spark(198, 212, 16)
    return "night", o


def COOP_BATTLE():
    o = at(84, 122, 1.0, -28, sword()) + at(172, 122, 1.0, 28, sword())
    o += at(92, 142, 1.08, -9, shield(BLUE, BLUE_L, BLUE_D)) + at(166, 152, 1.08, 9, shield(GREEN, GREEN_L, GREEN_D))
    for x, y, t in ((92, 138, -9), (166, 148, 9)):
        pts = [((26 if k % 2 == 0 else 11) * math.cos(math.radians(k * 36 - 90)), (26 if k % 2 == 0 else 11) * math.sin(math.radians(k * 36 - 90))) for k in range(10)]
        o += at(x, y, 1, t, p(poly(pts), GOLD_L, 5))
    return "amber", o


def COOP_RUN():
    cup = "M70 48H186Q186 130 142 148V172H114V148Q70 130 70 48Z"
    o = ""
    for s in (1, -1):
        d = "M58 -74H92Q104 -74 102 -58Q96 -14 46 -8L48 -24Q78 -32 84 -58H58Z"
        o += at(128, 130, 1, 0, heavy(d, w=10) + p(d, GOLD) + f("M62 -70H90Q98 -70 97 -62H62Z", GOLD_L), s)
    base = "M86 206H170V228H86Z"
    o += heavy(cup, base, "M100 172H156V206H100Z") + p(cup, GOLD) + f("M76 54H100Q98 112 124 144Q78 126 76 54Z", GOLD_L) + f("M158 54H180Q178 122 140 142Q160 112 158 54Z", GOLD_D)
    o += p("M62 40H194V58H62Z", GOLD) + f("M66 43H190V48H66Z", GOLD_L) + p("M100 172H156V206H100Z", GOLD_D) + p(base, WOOD) + f("M90 210H166V215H90Z", WOOD_L) + p("M106 160H150V174H106Z", GOLD)
    for x, y, c, l in ((128, 76, BLUE, BLUE_L), (104, 98, GREEN, GREEN_L), (152, 98, PURPLE, PURPLE_L), (128, 120, RED, RED_L)):
        o += p(f"M{x} {y - 15}L{x + 15} {y}L{x} {y + 15}L{x - 15} {y}Z", c, 5) + f(f"M{x} {y - 10}L{x - 10} {y}H{x}Z", l)
    o += spark(206, 184, 17) + spark(48, 196, 13)
    return "blue", o


def HIDDEN():
    "stands for a hidden one in the game until it is earned; Steam has its own"
    d = "M84 100Q84 50 130 50Q178 50 178 94Q178 122 154 136Q144 142 144 158H112Q110 128 130 116Q146 108 146 96Q146 78 130 78Q116 78 116 100Z"
    o = heavy(d, circle(128, 190, 19)) + p(d, GOLD) + f("M89 96Q90 55 130 55Q156 55 168 74Q150 62 130 64Q104 66 102 96Z", GOLD_L) + p(circle(128, 190, 19), GOLD) + f("M113 190A15 15 0 0 1 128 175V181A9 9 0 0 0 119 190Z", GOLD_L)
    return "black", o


def draw(name):
    kind, body = globals()[name]()
    (d, col), rest = ground(kind, n=9)
    return f'<svg viewBox="0 0 256 256" width="256" height="256" xmlns="http://www.w3.org/2000/svg">{f(d, col)}{rest}{body}{frame()}</svg>'


def grey(im):
    "not earned yet: the same drawing in dull, darker grey"
    g = im.convert("L").point(lambda v: int(26 + v * .47))
    return Image.merge("RGB", (g.point(lambda v: int(v * 1.0)), g.point(lambda v: int(v * .97)), g.point(lambda v: int(v * .99))))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--ids", default="")
    a.add_argument("--sheet", default="")
    o = a.parse_args()
    all_ids = [x["id"] for x in json.loads((ROOT / "godot/data/achievements.json").read_text())] + ["HIDDEN"]
    ids = o.ids.split(",") if o.ids else all_ids
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for i in ids:
            (pathlib.Path(tmp) / f"{i}.svg").write_text(draw(i))
        subprocess.run(["godot", "--headless", "--path", str(ROOT), "-s", "res://tools/achievements/icons.gd", "--", tmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for i in ids:
            im = Image.open(pathlib.Path(tmp) / f"{i}.png").convert("RGB").resize((256, 256), Image.LANCZOS)
            if i != "HIDDEN":
                im.save(OUT / f"{i}.png", optimize=True)
            grey(im).save(OUT / f"{i}_locked.png", optimize=True)
    if o.sheet:
        ids = [i for i in ids if i != "HIDDEN"]
        cols = 6
        rows = -(-len(ids) // cols)
        s = Image.new("RGB", (cols * 212 + 12, rows * 212 + 12), "#2a2226")
        for k, i in enumerate(ids):
            s.paste(Image.open(OUT / f"{i}.png").resize((200, 200), Image.LANCZOS), (12 + k % cols * 212, 12 + k // cols * 212))
        s.save(o.sheet)


if __name__ == "__main__":
    main()

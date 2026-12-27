"""Draws the HUD's icons: white shapes on clear ground, tinted by the client.

Run from the frontend folder (needs Pillow):  python tools/make_icons.py
Writes assets/ui/icons/<name>.png at 64x64, drawn at 4x and scaled down.
"""

import math
import os

from PIL import Image, ImageDraw

SIZE = 64
SCALE = 4
S = SIZE * SCALE
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "ui", "icons")
WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)


def canvas():
    img = Image.new("RGBA", (S, S), CLEAR)
    return img, ImageDraw.Draw(img)


def u(v):
    """Units of a 64-pixel icon to canvas pixels."""
    return v * SCALE


def card(d, cx, cy, w, h, angle, fill=WHITE, outline=None, width=0):
    """A rounded card shape turned by `angle` degrees about its centre."""
    a = math.radians(angle)
    r = min(w, h) * 0.14
    pts = []
    for (qx, qy, start) in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(7):
            t = math.radians(start + i * 15)
            x, y = qx + r * math.cos(t), qy + r * math.sin(t)
            pts.append((u(cx + x * math.cos(a) - y * math.sin(a)), u(cy + x * math.sin(a) + y * math.cos(a))))
    d.polygon(pts, fill=fill, outline=outline, width=width)


def hand():
    img, d = canvas()
    for angle, dx in ((-22, -9), (0, 0), (22, 9)):
        card(d, 32 + dx, 34, 22, 32, angle, fill=WHITE, outline=CLEAR, width=int(u(2.2)))
    return img


def library():
    img, d = canvas()
    # A deck seen from the side: the top card, and the edges of the cards under it. Each card
    # is drawn from the back, after a clear gap just under the one in front of it.
    for i in (3, 2, 1, 0):
        y = 18 + i * 6
        d.rounded_rectangle([u(16), u(y), u(48), u(y + 14)], radius=u(0.5), fill=CLEAR)
        d.rounded_rectangle([u(16), u(y), u(48), u(y + 12)], radius=u(0.75), fill=WHITE)
    return img


def graveyard():
    img, d = canvas()
    d.rounded_rectangle([u(18), u(10), u(46), u(56)], radius=u(13), fill=WHITE)
    d.rectangle([u(18), u(24), u(46), u(56)], fill=WHITE)
    d.rectangle([u(10), u(52), u(54), u(58)], fill=WHITE)
    # A cross cut out of the stone.
    d.rectangle([u(30), u(20), u(34), u(42)], fill=CLEAR)
    d.rectangle([u(24), u(26), u(40), u(30)], fill=CLEAR)
    return img


def exile():
    img, d = canvas()
    d.ellipse([u(8), u(8), u(56), u(56)], outline=WHITE, width=u(6))
    d.ellipse([u(22), u(22), u(42), u(42)], fill=WHITE)
    # Swirl arms.
    for k in range(3):
        a = math.radians(k * 120)
        pts = []
        for i in range(12):
            t = a + i * 0.12
            r = 10 + i * 1.3
            pts.append((u(32 + r * math.cos(t)), u(32 + r * math.sin(t))))
        d.line(pts, fill=WHITE, width=u(4), joint="curve")
    return img


def crown():
    img, d = canvas()
    d.polygon([(u(8), u(20)), (u(20), u(34)), (u(32), u(12)), (u(44), u(34)), (u(56), u(20)), (u(52), u(48)), (u(12), u(48))], fill=WHITE)
    d.rectangle([u(12), u(51), u(52), u(56)], fill=WHITE)
    for x, y in ((8, 18), (32, 10), (56, 18)):
        d.ellipse([u(x - 4), u(y - 4), u(x + 4), u(y + 4)], fill=WHITE)
    return img


def sword():
    img, d = canvas()

    def blade(flip):
        def p(x, y):
            return (u(64 - x), u(y)) if flip else (u(x), u(y))

        d.polygon([p(10, 8), p(16, 8), p(44, 36), p(38, 42), p(10, 14)], fill=WHITE)
        d.polygon([p(34, 46), p(48, 32), p(51, 35), p(37, 49)], fill=WHITE)
        d.line([p(44, 42), p(54, 52)], fill=WHITE, width=u(5))
        d.ellipse([*p(51, 51), *p(58, 58)] if not flip else [u(64 - 58), u(51), u(64 - 51), u(58)], fill=WHITE)

    blade(False)
    blade(True)
    return img


def heart():
    img, d = canvas()
    d.ellipse([u(8), u(12), u(34), u(38)], fill=WHITE)
    d.ellipse([u(30), u(12), u(56), u(38)], fill=WHITE)
    d.polygon([(u(9.5), u(30)), (u(54.5), u(30)), (u(32), u(56))], fill=WHITE)
    return img


def drop():
    img, d = canvas()
    d.ellipse([u(16), u(26), u(48), u(58)], fill=WHITE)
    d.polygon([(u(32), u(6)), (u(17.5), u(36)), (u(46.5), u(36))], fill=WHITE)
    return img


def poison():
    img = drop()
    d = ImageDraw.Draw(img)
    # A small skull cut out of the drop.
    d.ellipse([u(25), u(33), u(39), u(46)], fill=CLEAR)
    d.rectangle([u(28), u(44), u(36), u(50)], fill=CLEAR)
    d.ellipse([u(28), u(37), u(31.5), u(40.5)], fill=WHITE)
    d.ellipse([u(32.5), u(37), u(36), u(40.5)], fill=WHITE)
    return img


def bolt():
    img, d = canvas()
    d.polygon([(u(36), u(4)), (u(14), u(36)), (u(30), u(36)), (u(24), u(60)), (u(50), u(24)), (u(34), u(24)), (u(42), u(4))], fill=WHITE)
    return img


def star():
    img, d = canvas()
    pts = []
    for i in range(10):
        r = 27 if i % 2 == 0 else 11
        a = math.radians(-90 + i * 36)
        pts.append((u(32 + r * math.cos(a)), u(34 + r * math.sin(a))))
    d.polygon(pts, fill=WHITE)
    return img


def counter():
    img, d = canvas()
    d.ellipse([u(10), u(10), u(54), u(54)], outline=WHITE, width=u(6))
    d.ellipse([u(24), u(24), u(40), u(40)], fill=WHITE)
    return img


def sun():
    img, d = canvas()
    d.ellipse([u(20), u(20), u(44), u(44)], fill=WHITE)
    for k in range(8):
        a = math.radians(k * 45)
        d.line([(u(32 + 16 * math.cos(a)), u(32 + 16 * math.sin(a))), (u(32 + 28 * math.cos(a)), u(32 + 28 * math.sin(a)))], fill=WHITE, width=u(5))
    return img


def skull():
    img, d = canvas()
    d.ellipse([u(12), u(8), u(52), u(44)], fill=WHITE)
    d.rounded_rectangle([u(20), u(36), u(44), u(56)], radius=u(4), fill=WHITE)
    d.ellipse([u(19), u(22), u(30), u(33)], fill=CLEAR)
    d.ellipse([u(34), u(22), u(45), u(33)], fill=CLEAR)
    d.polygon([(u(32), u(34)), (u(29), u(40)), (u(35), u(40))], fill=CLEAR)
    for x in (26, 32, 38):
        d.rectangle([u(x - 1), u(48), u(x + 1), u(56)], fill=CLEAR)
    return img


def flame():
    img, d = canvas()
    d.ellipse([u(14), u(28), u(50), u(60)], fill=WHITE)
    d.polygon([(u(30), u(2)), (u(14.5), u(42)), (u(49.5), u(42)), (u(44), u(20)), (u(38), u(28))], fill=WHITE)
    d.ellipse([u(25), u(40), u(39), u(55)], fill=CLEAR)
    return img


def tree():
    img, d = canvas()
    d.ellipse([u(10), u(6), u(54), u(42)], fill=WHITE)
    d.polygon([(u(28), u(36)), (u(36), u(36)), (u(40), u(58)), (u(24), u(58))], fill=WHITE)
    return img


def diamond():
    img, d = canvas()
    d.polygon([(u(32), u(6)), (u(56), u(32)), (u(32), u(58)), (u(8), u(32))], outline=WHITE, width=u(6))
    d.polygon([(u(32), u(22)), (u(42), u(32)), (u(32), u(42)), (u(22), u(32))], fill=WHITE)
    return img


def pin():
    img, d = canvas()
    d.ellipse([u(20), u(6), u(44), u(30)], fill=WHITE)
    d.polygon([(u(22), u(24)), (u(42), u(24)), (u(46), u(38)), (u(18), u(38))], fill=WHITE)
    d.line([(u(32), u(38)), (u(32), u(60))], fill=WHITE, width=u(4))
    return img


def person():
    img, d = canvas()
    d.ellipse([u(21), u(8), u(43), u(30)], fill=WHITE)
    d.ellipse([u(10), u(34), u(54), u(78)], fill=WHITE)
    return img


def throne():
    """The monarch: a high-backed throne (the commander has the crown)."""
    img, d = canvas()
    # The back, with a point at each corner and a panel cut out.
    d.polygon([(u(17), u(2)), (u(24), u(10)), (u(32), u(2)), (u(40), u(10)), (u(47), u(2)), (u(47), u(40)), (u(17), u(40))], fill=WHITE)
    d.rounded_rectangle([u(25), u(17), u(39), u(33)], radius=u(2), fill=CLEAR)
    # Arms on posts, the seat, and legs.
    for x in (6, 48):
        d.rounded_rectangle([u(x), u(27), u(x + 10), u(33)], radius=u(3), fill=WHITE)
    for x in (9, 49):
        d.rectangle([u(x), u(30), u(x + 6), u(62)], fill=WHITE)
    d.rectangle([u(9), u(42), u(55), u(51)], fill=WHITE)
    return img


def banner():
    """The initiative: a swallow-tailed banner on its pole."""
    img, d = canvas()
    d.rounded_rectangle([u(10), u(4), u(16), u(60)], radius=u(3), fill=WHITE)
    d.polygon([(u(19), u(8)), (u(57), u(8)), (u(46), u(22)), (u(57), u(36)), (u(19), u(36))], fill=WHITE)
    return img


def gate():
    """A dungeon: an arch with its grating half down."""
    img, d = canvas()
    d.rounded_rectangle([u(8), u(6), u(56), u(70)], radius=u(22), fill=WHITE)
    d.rounded_rectangle([u(17), u(15), u(47), u(70)], radius=u(14), fill=CLEAR)
    d.rectangle([u(0), u(59), u(64), u(64)], fill=CLEAR)
    for x in (24, 32, 40):
        d.rectangle([u(x - 2), u(15), u(x + 2), u(42)], fill=WHITE)
        d.polygon([(u(x - 2), u(42)), (u(x + 2), u(42)), (u(x), u(48))], fill=WHITE)
    for y in (24, 34):
        d.rectangle([u(17), u(y - 2), u(47), u(y + 2)], fill=WHITE)
    return img


def city():
    """The city's blessing: a stepped tower under a ray of light."""
    img, d = canvas()
    for x0, y0, x1 in ((8, 46, 56), (15, 34, 49), (23, 22, 41)):
        d.rectangle([u(x0), u(y0), u(x1), u(y0 + 10)], fill=WHITE)
    d.rectangle([u(28), u(46), u(36), u(56)], fill=CLEAR)
    for a in (-90, -135, -45):
        r = math.radians(a)
        d.line([(u(32 + 5 * math.cos(r)), u(17 + 5 * math.sin(r))), (u(32 + 14 * math.cos(r)), u(17 + 14 * math.sin(r)))], fill=WHITE, width=u(4))
    return img


def ring():
    """The Ring: a plain band seen from a little above."""
    img, d = canvas()
    d.ellipse([u(4), u(12), u(60), u(54)], fill=WHITE)
    d.ellipse([u(13), u(15), u(51), u(41)], fill=CLEAR)
    return img


def book():
    """An enduring story: an open book."""
    img, d = canvas()
    d.polygon([(u(30), u(16)), (u(20), u(11)), (u(5), u(12)), (u(5), u(50)), (u(20), u(49)), (u(30), u(54))], fill=WHITE)
    d.polygon([(u(34), u(16)), (u(44), u(11)), (u(59), u(12)), (u(59), u(50)), (u(44), u(49)), (u(34), u(54))], fill=WHITE)
    return img


def chevrons():
    """Speed: chevrons pointing ahead."""
    img, d = canvas()
    for x in (6, 22, 38):
        d.polygon([(u(x), u(12)), (u(x + 9), u(12)), (u(x + 22), u(32)), (u(x + 9), u(52)), (u(x), u(52)), (u(x + 13), u(32))], fill=WHITE)
    return img


def shield():
    """An emblem: a shield with a star cut out."""
    img, d = canvas()
    d.polygon([(u(8), u(8)), (u(56), u(8)), (u(56), u(32)), (u(48), u(47)), (u(32), u(60)), (u(16), u(47)), (u(8), u(32))], fill=WHITE)
    pts = []
    for k in range(10):
        r = 15 if k % 2 == 0 else 6
        a = math.radians(-90 + k * 36)
        pts.append((u(32 + r * math.cos(a)), u(30 + r * math.sin(a))))
    d.polygon(pts, fill=CLEAR)
    return img


def rays():
    """Day: a sun with a ring of short rays (white mana's has long ones)."""
    img, d = canvas()
    d.ellipse([u(18), u(18), u(46), u(46)], fill=WHITE)
    for k in range(12):
        a = math.radians(k * 30)
        w = math.radians(8)
        d.polygon([(u(32 + 18 * math.cos(a - w)), u(32 + 18 * math.sin(a - w))), (u(32 + 18 * math.cos(a + w)), u(32 + 18 * math.sin(a + w))), (u(32 + 29 * math.cos(a)), u(32 + 29 * math.sin(a)))], fill=WHITE)
    return img


def moon():
    """Night: a crescent."""
    img, d = canvas()
    d.ellipse([u(8), u(6), u(60), u(58)], fill=WHITE)
    d.ellipse([u(22), u(0), u(68), u(46)], fill=CLEAR)
    return img


def fallout():
    """Radiation counters: three blades around a core."""
    img, d = canvas()
    for a in (-90, 30, 150):
        d.pieslice([u(4), u(4), u(60), u(60)], a - 30, a + 30, fill=WHITE)
    d.ellipse([u(22), u(22), u(42), u(42)], fill=CLEAR)
    d.ellipse([u(26), u(26), u(38), u(38)], fill=WHITE)
    return img


def padlock():
    """Something a player can't do."""
    img, d = canvas()
    d.arc([u(19), u(6), u(45), u(40)], 180, 360, fill=WHITE, width=u(6))
    d.rectangle([u(19), u(22), u(25), u(32)], fill=WHITE)
    d.rectangle([u(39), u(22), u(45), u(32)], fill=WHITE)
    d.rounded_rectangle([u(11), u(29), u(53), u(58)], radius=u(6), fill=WHITE)
    d.ellipse([u(28), u(36), u(36), u(44)], fill=CLEAR)
    d.rectangle([u(30), u(41), u(34), u(51)], fill=CLEAR)
    return img


def dome():
    """A shield over a player: a dome of light with a figure in it."""
    img, d = canvas()
    d.arc([u(5), u(7), u(59), u(61)], 180, 360, fill=WHITE, width=u(6))
    d.rectangle([u(5), u(50), u(59), u(55)], fill=WHITE)
    d.rectangle([u(5), u(33), u(11), u(52)], fill=WHITE)
    d.rectangle([u(53), u(33), u(59), u(52)], fill=WHITE)
    d.ellipse([u(26), u(21), u(38), u(33)], fill=WHITE)
    d.pieslice([u(20), u(35), u(44), u(65)], 180, 360, fill=WHITE)
    return img


def again():
    """Another turn: an arrow going round."""
    img, d = canvas()
    d.arc([u(9), u(9), u(55), u(55)], 20, 310, fill=WHITE, width=u(7))
    d.polygon([(u(40), u(22)), (u(60), u(26)), (u(57), u(5))], fill=WHITE)
    return img


def hills():
    """Lands to play: two peaks."""
    img, d = canvas()
    d.polygon([(u(4), u(54)), (u(24), u(14)), (u(37), u(39)), (u(43), u(28)), (u(60), u(54))], fill=WHITE)
    return img


def eye():
    """A curse: somebody's eye on the player."""
    img, d = canvas()
    d.chord([u(4), u(12), u(60), u(72)], 195, 345, fill=WHITE)
    d.chord([u(4), u(-8), u(60), u(52)], 15, 165, fill=WHITE)
    d.ellipse([u(22), u(20), u(42), u(40)], fill=CLEAR)
    d.ellipse([u(27), u(25), u(37), u(35)], fill=WHITE)
    for x, y in ((14, 8), (32, 3), (50, 8)):
        d.line([(u(x), u(y)), (u(32 + (x - 32) * 0.8), u(y + 8))], fill=WHITE, width=u(4))
    return img


def coins():
    """The ante."""
    img, d = canvas()
    for y in (42, 28, 14):
        d.ellipse([u(9), u(y - 2), u(55), u(y + 16)], fill=CLEAR)
        d.rectangle([u(10), u(y + 5), u(54), u(y + 10)], fill=WHITE)
        d.ellipse([u(10), u(y + 2), u(54), u(y + 17)], fill=WHITE)
        d.ellipse([u(10), u(y - 2), u(54), u(y + 12)], fill=CLEAR)
        d.ellipse([u(12), u(y - 1), u(52), u(y + 10)], fill=WHITE)
    return img


ICONS = {
    "hand": hand,
    "library": library,
    "graveyard": graveyard,
    "exile": exile,
    "commander": crown,
    "commander_damage": sword,
    "life": heart,
    "poison": poison,
    "energy": bolt,
    "experience": star,
    "counter": counter,
    "mana_w": sun,
    "mana_u": drop,
    "mana_b": skull,
    "mana_r": flame,
    "mana_g": tree,
    "mana_c": diamond,
    "pin": pin,
    "person": person,
    "monarch": throne,
    "initiative": banner,
    "dungeon": gate,
    "city": city,
    "ring": ring,
    "story": book,
    "speed": chevrons,
    "emblem": shield,
    "day": rays,
    "night": moon,
    "radiation": fallout,
    "locked": padlock,
    "ward": dome,
    "turns": again,
    "land": hills,
    "curse": eye,
    "ante": coins,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, draw in ICONS.items():
        draw().resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(OUT, f"{name}.png"))
    print(f"wrote {len(ICONS)} icons to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()

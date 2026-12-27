"""Builds the Discord pack: every picture in `discord/`, checked against
Discord's sizes and limits. Needs Pillow.

    python build.py GAME

GAME: the game's `frontend` folder (its portraits, landscapes and icons). The
props in `props/` are made first, by `render_props.py`.
"""

import importlib.util
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

HERE = pathlib.Path(__file__).resolve().parent
PACK = HERE.parent
SITE = PACK.parent
GAME = pathlib.Path(sys.argv[1])
MENU = GAME / "assets/ui/menu"

# The site's colours.
BACK, BAND, INK = (11, 12, 14), (20, 16, 13), (240, 237, 234)
COPPER, COPPER_LIT, EDGE = (201, 122, 69), (255, 208, 164), (168, 122, 85)

KB, MB = 1024, 1024 * 1024

spec = importlib.util.spec_from_file_location("make_icons", HERE / "make_icons.py")
hud = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hud)

made = []


def font(size, name="Piazzolla-ExtraBold"):
    return ImageFont.truetype(str(SITE / f"fonts/{name}.ttf"), size)


def save(im, path, size, limit, **how):
    """Saves a picture and checks it against Discord's limits."""
    out = PACK / path
    out.parent.mkdir(parents=True, exist_ok=True)
    assert im.size == size, (path, im.size, size)
    if out.suffix == ".jpg":
        im.convert("RGB").save(out, quality=93, subsampling=0, optimize=True)
    else:
        im.save(out, optimize=True, **how)
    assert out.stat().st_size <= limit, (path, out.stat().st_size, limit)
    made.append((path, size, out.stat().st_size))


def cover(im, size, at=(0.5, 0.5)):
    return ImageOps.fit(im.convert("RGB"), size, Image.LANCZOS, centering=at)


def art(name):
    return Image.open(MENU / f"{name}.jpg")


def icon(name):
    """A white icon as a mask: the menu's (a file) or the HUD's (drawn)."""
    if hasattr(hud, name):
        im = getattr(hud, name)()
    else:
        im = Image.open(MENU / f"icons/{name}.png").convert("RGBA")
    # (What is dark in one is a hole in it.)
    a = ImageChops.multiply(im.getchannel("A"), im.convert("RGB").convert("L").point(lambda v: max(0, min(255, (v - 50) * 3))))
    a = a.crop(a.getbbox())
    side = max(a.size)
    square = Image.new("L", (side, side), 0)
    square.paste(a, ((side - a.width) // 2, (side - a.height) // 2))
    return square


def ramp(size, stops, across=False):
    """A mask that goes through `stops` (place 0 to 1, value) down or across."""
    n = size[0] if across else size[1]
    line = Image.new("L", (n, 1))
    values = []
    for i in range(n):
        t = i / max(1, n - 1)
        for (a, va), (b, vb) in zip(stops, stops[1:]):
            if a <= t <= b:
                values.append(int(va + (vb - va) * (t - a) / max(1e-6, b - a)))
                break
    line.putdata(values)
    return line.resize(size) if across else line.rotate(-90, expand=True).resize(size)


def shade(im, mask, colour=BACK):
    im.paste(Image.new("RGB", im.size, colour), (0, 0), mask)


def glow(size, centre, reach, strength):
    """A soft round light, as a mask."""
    small = Image.new("L", (size[0] // 8, size[1] // 8), 0)
    x, y, r = centre[0] / 8, centre[1] / 8, reach / 8
    ImageDraw.Draw(small).ellipse((x - r, y - r, x + r, y + r), fill=strength)
    return small.filter(ImageFilter.GaussianBlur(r * 0.55)).resize(size, Image.BICUBIC)


def logo(side):
    im = Image.open(GAME / "assets/ui/branding/logo_large.png").convert("RGBA").getchannel("A")
    im = im.crop(im.getbbox())
    im.thumbnail((side, side), Image.LANCZOS)
    square = Image.new("L", (side, side), 0)
    square.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return square


def warm(size):
    """White into copper light, for the logo and titles."""
    im = Image.new("RGB", size, (255, 255, 255))
    im.paste(Image.new("RGB", size, (255, 190, 135)), (0, 0), ramp(size, [(0, 0), (0.35, 0), (1, 255)]))
    return im


def put(im, mask, at, colour=None, shadow=0, dark=200):
    """Lays a mask onto a picture in a colour (or the warm one), over its shadow."""
    if shadow:
        pad = shadow * 3
        s = Image.new("L", (mask.width + 2 * pad, mask.height + 2 * pad), 0)
        s.paste(mask, (pad, pad))
        s = s.filter(ImageFilter.GaussianBlur(shadow)).point(lambda v: min(255, v * dark // 150))
        im.paste(Image.new("RGB", s.size, (4, 4, 6)), (at[0] - pad, at[1] - pad + shadow // 2), s)
    fill = Image.new("RGB", mask.size, colour) if colour else warm(mask.size)
    im.paste(fill, at, mask)


def words(text, size, name="Piazzolla-ExtraBold"):
    f = font(size, name)
    x0, y0, x1, y1 = f.getbbox(text)
    m = Image.new("L", (x1 - x0 + 4, y1 - y0 + 4), 0)
    ImageDraw.Draw(m).text((2 - x0, 2 - y0), text, font=f, fill=255)
    return m


# --- The server's own pictures --------------------------------------------------------


def badge(side, ground=(24, 20, 19), ember=COPPER, share=0.78):
    """The logo on a dark ground with the kiln's light under it."""
    im = Image.new("RGB", (side, side), ground)
    shade(im, glow((side, side), (side // 2, int(side * 0.98)), int(side * 0.46), 210), ember)
    shade(im, glow((side, side), (side // 2, int(side * 1.08)), int(side * 0.26), 230), (255, 178, 98))
    m = logo(int(side * share))
    put(im, m, ((side - m.width) // 2, (side - m.height) // 2), shadow=side // 40)
    return im


def slanted(size, pictures, lean=0.16, gap=8):
    """Tall pictures side by side, with leaning copper lines between them. Each
    is a picture, what is to be in its middle (0 to 1 across), and its width."""
    w, h = size[0] * 2, size[1] * 2
    im = Image.new("RGB", (w, h), BACK)
    lean = int(h * lean)
    step = (w + lean) / sum(p[2] for p in pictures)
    left, edges = -lean, []
    for name, x, wide_ in pictures:
        width = int(step * wide_)
        box = (int(left), 0, int(left) + width + lean, h)
        whole = art(name).convert("RGB")
        scale = max(h / whole.height, (box[2] - box[0]) / whole.width)
        whole = whole.resize((round(whole.width * scale), round(whole.height * scale)), Image.LANCZOS)
        # (High up, where faces are, the leaning part stands a little to the right.)
        at = int(whole.width * x - (box[2] - box[0]) / 2 - lean * 0.2)
        at = max(0, min(whole.width - (box[2] - box[0]), at))
        part = whole.crop((at, 0, at + box[2] - box[0], h))
        mask = Image.new("L", part.size, 0)
        ImageDraw.Draw(mask).polygon([(lean, 0), (part.width, 0), (part.width - lean, h), (0, h)], fill=255)
        im.paste(part, box[:2], mask)
        edges.append((left + lean, 0, left, h))
        left += width
    d = ImageDraw.Draw(im)
    for e in edges[1:]:
        d.line(e, fill=(24, 14, 9), width=gap * 5)
        d.line(e, fill=COPPER, width=gap * 2)
        d.line(e, fill=COPPER_LIT, width=gap // 2)
    return im.resize(size, Image.LANCZOS)


def server():
    save(badge(1024).resize((512, 512), Image.LANCZOS), "server/icon.png", (512, 512), 8 * MB)
    save(
        badge(1024, (120, 62, 30), (238, 150, 88)).resize((512, 512), Image.LANCZOS),
        "server/bot_avatar.png", (512, 512), 8 * MB,
    )

    # The server's name lies over its top left: that stays dark.
    full = (1920, 1080)
    im = slanted(full, [
        ("portraits/torin", 0.60, 1), ("portraits/neris", 0.53, 1), ("portraits/lucien", 0.56, 1),
        ("portraits/rikka", 0.52, 1), ("portraits/sylvan", 0.52, 1),
    ])
    shade(im, ramp(full, [(0, 200), (0.12, 130), (0.28, 0), (1, 0)]))
    save(im, "server/banner.jpg", full, 10 * MB)

    # The invite's card lies over the middle: the characters stand beside it.
    im = slanted(full, [
        ("portraits/akane", 0.55, 1), ("portraits/uriel", 0.5, 1), ("backgrounds/valley", 0.5, 2.3),
        ("portraits/veyr", 0.52, 1), ("portraits/kaelen", 0.62, 1),
    ])
    shade(im, ramp(full, [(0, 0), (0.3, 0), (0.42, 150), (0.58, 150), (0.7, 0), (1, 0)], across=True))
    save(im, "server/invite_background.jpg", full, 10 * MB)

    im = cover(Image.open(SITE / "img/hero.jpg"), full, (0.62, 0.5))
    shade(im, ramp(full, [(0, 60), (0.45, 0), (1, 60)]))
    shade(im, ramp(full, [(0, 235), (0.34, 170), (0.62, 0), (1, 0)], across=True))
    put(im, logo(330), (120, 250), shadow=14)
    put(im, words("Card Kiln", 170), (120, 640), shadow=12)
    put(im, words("A 3D facelift for your favourite rules engine", 40, "Inter-Medium"), (126, 830), INK, shadow=8)
    save(im, "server/discovery_cover.jpg", full, 10 * MB)


# --- Wide pictures --------------------------------------------------------------------


def strip(size, picture, at, sign, title, band=(0.0, 1.0)):
    """A title and its icon on the dark left of a picture. What matters stays in
    `band` (top and bottom, 0 to 1): the rest may be cut off."""
    w, h = size
    # (The picture fills the right two thirds, and comes out of the dark there.)
    im = Image.new("RGB", size, (15, 13, 13))
    part = cover(art(picture), (int(w * 0.68), h), at)
    im.paste(part, (w - part.width, 0), ramp(part.size, [(0, 0), (0.12, 25), (0.5, 220), (0.62, 255), (1, 255)], across=True))
    tall = h * (band[1] - band[0])
    middle = int(h * (band[0] + band[1]) / 2)
    r = int(tall * 0.27)
    x = int(tall * 0.42)
    ring = Image.new("RGBA", (r * 8, r * 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse((4, 4, r * 8 - 4, r * 8 - 4), fill=(*COPPER_LIT, 255))
    d.ellipse((14, 14, r * 8 - 14, r * 8 - 14), fill=(*COPPER, 255))
    d.ellipse((44, 44, r * 8 - 44, r * 8 - 44), fill=(28, 21, 17, 255))
    ring = ring.resize((r * 2, r * 2), Image.LANCZOS)
    im.paste(ring, (x - r, middle - r), ring)
    m = icon(sign)
    s = int(r * 1.02)
    m = m.resize((s, s), Image.LANCZOS)
    put(im, m, (x - s // 2, middle - s // 2))
    big = int(tall * 0.31)
    room = w * 0.72 - (x + r)
    while font(big).getlength(title) > room:
        big -= 2
    # (By its capitals: a tail under the line does not lift it.)
    f = font(big)
    cap = f.getbbox("H")
    m = Image.new("L", (int(f.getlength(title)) + 8, int(big * 1.6)), 0)
    ImageDraw.Draw(m).text((2, 0), title, font=f, fill=255)
    put(im, m, (x + r + int(tall * 0.12), middle - (cap[1] + cap[3]) // 2), shadow=max(4, h // 60))
    d = ImageDraw.Draw(im)
    if band == (0.0, 1.0):
        line = max(4, h // 60)
        d.rectangle((0, h - line, w, h), fill=COPPER)
    return im


CHANNELS = [
    ("welcome", "Welcome", "panels/multiplayer", (0.5, 0.45), "home"),
    ("rules", "Rules", "panels/pioneer", (0.5, 0.0), "shield"),
    ("announcements", "Announcements", "panels/play", (0.5, 0.0), "news"),
    ("roadmap", "Roadmap", "backgrounds/skylands", (0.5, 0.35), "map"),
    ("roles", "Roles", "backgrounds/ignis_vael", (0.5, 0.25), "person"),
    ("faq", "FAQ", "backgrounds/cliffside_ruins", (0.5, 0.5), "book"),
    ("find_a_game", "Find a game", "backgrounds/akane", (0.5, 0.05), "swords"),
    ("decks", "Decks", "panels/sealed", (0.5, 0.5), "hand"),
    ("puzzles", "Puzzles", "backgrounds/cathedral", (0.5, 0.35), "puzzle"),
    ("screenshots", "Screenshots", "backgrounds/coral_city", (0.5, 0.5), "mat"),
    ("custom_art", "Custom art", "backgrounds/snow_citadel", (0.5, 0.4), "edit"),
    ("bug_reports", "Bug reports", "panels/custom", (0.5, 0.0), "wrench"),
    ("suggestions", "Suggestions", "panels/commander", (0.5, 0.05), "star_on"),
    ("development", "Development", "backgrounds/volcano", (0.5, 0.45), "anvil"),
]

EVENTS = [
    ("game_night", "Game night", "backgrounds/torin", (0.5, 0.2), "table"),
    ("commander_night", "Commander night", "backgrounds/veronica", (0.5, 0.15), "crown"),
    ("draft_night", "Draft night", "panels/draft", (0.5, 0.25), "tray"),
    ("tournament", "Tournament", "backgrounds/kaelen", (0.5, 0.2), "swords"),
    ("release", "New release", "panels/multiplayer", (0.5, 0.45), "box"),
]


def wide():
    for name, title, picture, at, sign in CHANNELS:
        save(strip((1600, 400), picture, at, sign, title), f"channels/{name}.png", (1600, 400), 10 * MB)
    for name, title, picture, at, sign in EVENTS:
        im = strip((1760, 704), picture, at, sign, title, (0.2, 0.8))
        save(im, f"events/{name}.jpg", (1760, 704), 10 * MB)


# --- Roles ----------------------------------------------------------------------------

ROLES = [
    ("developer", "anvil", (0xC9, 0x7A, 0x45)),
    ("moderator", "shield", (0x3F, 0x8F, 0xD6)),
    ("contributor", "wrench", (0x8E, 0x6B, 0xD9)),
    ("tester", "find", (0x2F, 0xA3, 0x7C)),
    ("event_host", "crown", (0xD0, 0x9A, 0x2C)),
]

# The mana symbols, from the game's symbol font (Mana, by Andrew Gioia): each one's
# character, and its disc's colour as printed. As the game draws them (symbols.rs).
MANA = {
    "white": (0xE600, (247, 242, 191)), "blue": (0xE601, (170, 224, 250)), "black": (0xE602, (203, 194, 191)),
    "red": (0xE603, (249, 170, 143)), "green": (0xE604, (155, 211, 174)), "colorless": (0xE904, (204, 197, 192)),
}


def disc(side, colour, sign, share=0.62, square=False):
    """An icon in white on a coloured disc (or rounded square) with a lit edge."""
    n = side * 8
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lit = tuple(min(255, int(c + (255 - c) * 0.4)) for c in colour)

    def shape(inset, fill):
        box = (inset, inset, n - 1 - inset, n - 1 - inset)
        if square:
            d.rounded_rectangle(box, n * 0.22 - inset, fill=fill)
        else:
            d.ellipse(box, fill=fill)

    shape(0, (*lit, 255))
    shape(n // 22, (*colour, 255))
    s = int(n * share)
    m = icon(sign).resize((s, s), Image.LANCZOS)
    im.paste(Image.new("RGBA", (s, s), (255, 255, 255, 255)), ((n - s) // 2, (n - s) // 2), m)
    return im.resize((side, side), Image.LANCZOS)


def mana(side, name):
    """A mana symbol: the printed mark in black on its disc."""
    code, colour = MANA[name]
    n = side * 8
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, n - 1, n - 1), fill=(*colour, 255))
    f = ImageFont.truetype(str(GAME / "assets/fonts/Mana.ttf"), n)
    left, top, right, bottom = f.getbbox(chr(code))
    share = (0.78 if name == "white" else 0.7) * n / max(right - left, bottom - top)
    f = ImageFont.truetype(str(GAME / "assets/fonts/Mana.ttf"), int(n * share))
    left, top, right, bottom = f.getbbox(chr(code))
    ImageDraw.Draw(im).text(((n - left - right) / 2, (n - top - bottom) / 2), chr(code), font=f, fill=(13, 13, 13, 255))
    return im.resize((side, side), Image.LANCZOS)


def roles():
    for name, sign, colour in ROLES:
        save(disc(64, colour, sign), f"roles/{name}.png", (64, 64), 256 * KB)
    for name in MANA:
        save(mana(64, name), f"roles/{name}.png", (64, 64), 256 * KB)


# --- Emoji ----------------------------------------------------------------------------

# Each face: its middle, and half the side of the square round it (of 390).
FACES = {
    "akane": (212, 125, 122), "ignis_vael": (195, 112, 100), "kaelen": (252, 100, 98),
    "lucien": (217, 124, 108), "malakor": (208, 140, 130), "neris": (208, 165, 112),
    "nyxelle": (222, 122, 112), "rikka": (200, 150, 122), "seraphine": (196, 132, 100),
    "sylvan": (202, 152, 132), "thalassa": (214, 122, 104), "torin": (232, 122, 108),
    "uriel": (195, 130, 92), "veronica": (246, 148, 106), "veyr": (202, 160, 102),
}


def face(name, side):
    x, y, r = (v * 1024 / 390 for v in FACES[name])
    r = min(r, x, y, 1024 - x, 1024 - y)
    box = tuple(int(v) for v in (x - r, y - r, x + r, y + r))
    return art(f"portraits/{name}").convert("RGB").crop(box).resize((side, side), Image.LANCZOS)


def framed(im, edge=COPPER, round_=0.22, line=0.035):
    n = im.width
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, n - 1, n - 1), n * round_, fill=255)
    out.paste(im, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle((0, 0, n - 1, n - 1), n * round_, outline=(*edge, 255), width=int(n * line))
    return out


# How much brighter those are made that are too dark when small.
BRIGHTER = {"poison": 1.6, "coin": 1.35, "turn": 1.3, "booster": 1.2, "night": 1.15}


def prop(name, side):
    im = Image.open(HERE / f"props/{name}.png").convert("RGBA")
    a = im.getchannel("A")
    im = ImageEnhance.Brightness(im.convert("RGB")).enhance(BRIGHTER.get(name, 1.0))
    im.putalpha(a)
    im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 12)).getbbox())
    scale = side / max(im.size)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return out


PROPS = ["d20", "coin", "monarch", "initiative", "day", "night", "turn", "booster", "skull", "poison", "energy"]
SIGNS = [
    ("yes", "tick", (0x3C, 0x95, 0x54)), ("no", "close", (0xD1, 0x4B, 0x35)),
    ("wip", "gear", (0xC9, 0x7A, 0x45)), ("fixed", "wrench", (0x2F, 0xA3, 0x7C)),
    ("idea", "star_on", (0xD0, 0x9A, 0x2C)), ("warning", "warn", (0xD9, 0x8A, 0x1E)),
]


def spinning(name):
    """A GIF of a prop's frames. (A GIF's edge is there or not: it is cut hard.)"""
    frames = []
    for k in range(20):
        im = Image.open(HERE / f"props/spin/{name}_{k:02}.png").convert("RGBA").resize((128, 128), Image.LANCZOS)
        a = im.getchannel("A").point(lambda v: 255 * (v > 128))
        flat = Image.new("RGB", im.size, (60, 48, 40))
        flat.paste(im, (0, 0), im.getchannel("A"))
        p = flat.quantize(127, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        p.paste(255, (0, 0), ImageChops.invert(a))
        frames.append(p)
    path = f"emoji/animated/{name}_spin.gif"
    save(
        frames[0], path, (128, 128), 256 * KB, save_all=True, append_images=frames[1:],
        duration=60, loop=0, disposal=2, transparency=255,
    )


def emoji():
    size = (128, 128)
    save(framed(badge(512, share=0.9)).resize(size, Image.LANCZOS), "emoji/cardkiln.png", size, 256 * KB)
    for name in FACES:
        save(framed(face(name, 512)).resize(size, Image.LANCZOS), f"emoji/{name}.png", size, 256 * KB)
    for name in PROPS:
        save(prop(name, 128), f"emoji/{name}.png", size, 256 * KB)
    for name in MANA:
        save(mana(128, name), f"emoji/color_{name}.png", size, 256 * KB)
    for name, sign, colour in SIGNS:
        save(disc(128, colour, sign, 0.6, True), f"emoji/{name}.png", size, 256 * KB)
    spinning("coin")
    spinning("d20")


# --- Stickers -------------------------------------------------------------------------

STICKERS = [
    ("gg", "GG", "rikka"), ("in_response", "In response", "neris"), ("attack", "Attack", "kaelen"),
    ("your_turn", "Your turn", "torin"), ("nice", "Nice", "akane"), ("no", "No", "malakor"),
    ("thinking", "Thinking", "lucien"), ("judge", "Judge", "uriel"),
]


def sticker(text, who):
    """A character in a copper ring, with a word on a plate over its foot."""
    n = 960
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box = (75, 6, n - 75, n - 144)
    side = box[2] - box[0]
    d.ellipse(box, fill=(255, 255, 255, 255))
    d.ellipse((box[0] + 14, box[1] + 14, box[2] - 14, box[3] - 14), fill=(*COPPER, 255))
    inner = side - 72
    mask = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, inner - 1, inner - 1), fill=255)
    im.paste(face(who, inner), (box[0] + 36, box[1] + 36), mask)
    big = 168
    while font(big).getlength(text) > n - 170:
        big -= 4
    f = font(big)
    w = max(400, int(f.getlength(text)) + 130)
    top, tall = 690, 236
    plate = ((n - w) // 2, top, (n + w) // 2, top + tall)
    d.rounded_rectangle(plate, 60, fill=(255, 255, 255, 255))
    d.rounded_rectangle((plate[0] + 14, plate[1] + 14, plate[2] - 14, plate[3] - 14), 48, fill=(*COPPER, 255))
    d.rounded_rectangle((plate[0] + 26, plate[1] + 26, plate[2] - 26, plate[3] - 26), 38, fill=(26, 20, 17, 255))
    cap = f.getbbox("H")
    y = top + tall // 2 - (cap[1] + cap[3]) // 2
    d.text(((n - f.getlength(text)) / 2, y), text, font=f, fill=(255, 238, 222, 255))
    return im


def outlined(name):
    """A prop with a sticker's white edge."""
    n = 960
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    p = prop(name, n - 90)
    im.paste(p, (45, 45))
    a = im.getchannel("A").resize((480, 480)).point(lambda v: 255 * (v > 90))
    a = a.filter(ImageFilter.MaxFilter(27)).filter(ImageFilter.GaussianBlur(4)).point(lambda v: max(0, min(255, (v - 96) * 4)))
    out = Image.new("RGBA", (n, n), (255, 255, 255, 0))
    out.paste(Image.new("RGBA", (n, n), (255, 255, 255, 255)), (0, 0), a.resize((n, n), Image.LANCZOS))
    out.alpha_composite(im)
    return out


def stickers():
    size = (320, 320)
    for name, text, who in STICKERS:
        save(sticker(text, who).resize(size, Image.LANCZOS), f"stickers/{name}.png", size, 512 * KB)
    for name in ("skull", "d20", "monarch", "booster"):
        save(outlined(name).resize(size, Image.LANCZOS), f"stickers/{name}.png", size, 512 * KB)


server()
wide()
roles()
emoji()
stickers()
for path, size, big in made:
    print(f"{path:36} {size[0]}x{size[1]}  {big / KB:7.0f} KB")

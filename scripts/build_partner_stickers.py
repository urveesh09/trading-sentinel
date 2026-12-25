"""Draw the partner P&L-level stickers (python-engine/assets/partner-*.webp).

[PL01 2026-12-02] The owner asked for a sticker with each P&L-level message: confetti (+25%/+50%), radiation
(back to +25%, down 25% for the darker DANGER version), fire (back to +10%) and a nuclear blast (down 50%). Drawn
here in the flat style of partner-stop.webp, so they are original artwork with no third-party licence.
[PL02 2026-12-08] A sigh (back at the starting amount).
[LP01 2026-12-25] A crying face (more than the promised 2 lots, partner_lot_promise).

Telegram static stickers: WEBP, 512 x 512, transparent. Each is drawn at 4x and reduced for smooth edges.

    python scripts/build_partner_stickers.py            # writes python-engine/assets/partner-*.webp
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SIZE = 512
K = 4                       # supersampling
S = SIZE * K
OUT = Path(__file__).resolve().parents[1] / "python-engine" / "assets"
FONT_CANDIDATES = ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf")


def _font(px: int) -> ImageFont.FreeTypeFont:
    for name in FONT_CANDIDATES:
        for base in ("", "C:/Windows/Fonts/", "/usr/share/fonts/truetype/dejavu/", "/Library/Fonts/"):
            try:
                return ImageFont.truetype(base + name, px)
            except OSError:
                continue
    raise SystemExit("no bold TrueType font found (arialbd.ttf or DejaVuSans-Bold.ttf)")


def _canvas() -> Image.Image:
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def _p(x: float, y: float) -> tuple:
    return (x * K, y * K)


def _finish(art: Image.Image, outline: int = 14, shadow: int = 10) -> Image.Image:
    """White sticker rim and a dark offset shadow (as partner-stop.webp), then reduce to 512."""
    alpha = art.getchannel("A")
    rim = alpha.filter(ImageFilter.MaxFilter(outline * K // 2 * 2 + 1))
    out = _canvas()
    shade = Image.new("RGBA", (S, S), (20, 20, 20, 255))
    shifted = Image.new("L", (S, S), 0)
    shifted.paste(rim, (shadow * K // 2, shadow * K))  # shifted, not wrapped round the edge
    out.paste(shade, (0, 0), shifted.point(lambda a: int(a * 0.85)))
    out.paste(Image.new("RGBA", (S, S), (255, 255, 255, 255)), (0, 0), rim)
    out.alpha_composite(art)
    return out.resize((SIZE, SIZE), Image.LANCZOS)


def _text(draw: ImageDraw.ImageDraw, centre: tuple, text: str, px: int, fill, stroke=None, width: int = 0) -> None:
    font = _font(px * K)
    draw.text(_p(*centre), text, font=font, fill=fill, anchor="mm",
              stroke_width=width * K, stroke_fill=stroke)


def _banner(img: Image.Image, y: float, text: str, fill, ink=(255, 255, 255, 255), px: int = 56,
            w: float = 400) -> None:
    d = ImageDraw.Draw(img)
    h = px * 1.45
    d.rounded_rectangle([_p(256 - w / 2, y - h / 2), _p(256 + w / 2, y + h / 2)], radius=22 * K,
                        fill=fill, outline=(255, 255, 255, 255), width=6 * K)
    _text(d, (256, y + 2), text, px, ink)


# --- confetti ball (🎊) ------------------------------------------------------------------------------------------

def _bezier(p0, p1, p2, p3, n: int = 40) -> list:
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def confetti() -> Image.Image:
    img = _canvas()
    d = ImageDraw.Draw(img)
    rnd = random.Random(25)
    colours = [(239, 68, 68), (250, 204, 21), (34, 197, 94), (59, 130, 246), (236, 72, 153), (168, 85, 247),
               (249, 115, 22)]
    cx, cy, r = 236, 350, 128
    mouth = (300, 262)
    # streamers: ribbons curling up and out of the opened ball
    for colour, end, c1, c2 in [((59, 130, 246), (150, 70), (240, 200), (120, 150)),
                                ((236, 72, 153), (300, 48), (330, 190), (250, 110)),
                                ((34, 197, 94), (440, 110), (380, 220), (360, 90)),
                                ((249, 115, 22), (460, 250), (400, 300), (420, 200))]:
        d.line([_p(*q) for q in _bezier(mouth, c1, c2, end)], fill=colour + (255,), width=16 * K, joint="curve")
    # confetti in a fan above the opening
    for _ in range(46):
        a = rnd.uniform(math.radians(-160), math.radians(-5))
        dist = rnd.uniform(70, 230)
        px, py = mouth[0] + dist * math.cos(a), mouth[1] + dist * math.sin(a) * 0.95
        if not (40 < px < 472 and 40 < py < 470):
            continue
        w, h, t = rnd.uniform(14, 24), rnd.uniform(8, 12), rnd.uniform(0, math.pi)
        corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        d.polygon([_p(px + x * math.cos(t) - y * math.sin(t), py + x * math.sin(t) + y * math.cos(t))
                   for x, y in corners], fill=rnd.choice(colours) + (255,))
    # the ball: the lower half, its band, and the upper half swung open on a hinge at the left
    d.pieslice([_p(cx - r, cy - r), _p(cx + r, cy + r)], 0, 180, fill=(220, 38, 38, 255))
    d.pieslice([_p(cx - r + 16, cy - r + 16), _p(cx + r - 16, cy + r - 16)], 20, 160, fill=(239, 68, 68, 255))
    d.rectangle([_p(cx - r, cy - 2), _p(cx + r, cy + 12)], fill=(250, 204, 21, 255))
    d.ellipse([_p(cx + 40, cy + 40), _p(cx + 80, cy + 66)], fill=(255, 255, 255, 120))
    lid = _canvas()
    ld = ImageDraw.Draw(lid)
    ld.pieslice([_p(cx - r, cy - r), _p(cx + r, cy + r)], 180, 360, fill=(220, 38, 38, 255))
    ld.pieslice([_p(cx - r + 16, cy - r + 16), _p(cx + r - 16, cy + r - 16)], 200, 340, fill=(239, 68, 68, 255))
    ld.rectangle([_p(cx - r, cy - 12), _p(cx + r, cy + 2)], fill=(250, 204, 21, 255))
    img.alpha_composite(lid.rotate(42, center=_p(cx - r, cy), resample=Image.BICUBIC))
    return _finish(img)


# --- radiation (☢️) ----------------------------------------------------------------------------------------------

def _trefoil(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, ink, back) -> None:
    for start in (-120, 0, 120):
        a0, a1 = start - 30 - 90, start + 30 - 90
        d.pieslice([_p(cx - r * 0.86, cy - r * 0.86), _p(cx + r * 0.86, cy + r * 0.86)], a0, a1, fill=ink)
    d.ellipse([_p(cx - r * 0.24, cy - r * 0.24), _p(cx + r * 0.24, cy + r * 0.24)], fill=back)
    d.ellipse([_p(cx - r * 0.15, cy - r * 0.15), _p(cx + r * 0.15, cy + r * 0.15)], fill=ink)


def radiation() -> Image.Image:
    img = _canvas()
    d = ImageDraw.Draw(img)
    cx = cy = 256
    d.ellipse([_p(36, 36), _p(476, 476)], fill=(17, 17, 17, 255))
    d.ellipse([_p(56, 56), _p(456, 456)], fill=(250, 204, 21, 255))
    _trefoil(d, cx, cy, 190, (17, 17, 17, 255), (250, 204, 21, 255))
    return _finish(img)


def danger() -> Image.Image:
    """The darker one for "down 25%": radiation on hazard stripes, a red rim and DANGER."""
    img = _canvas()
    d = ImageDraw.Draw(img)
    stripes = _canvas()
    sd = ImageDraw.Draw(stripes)
    sd.rectangle([0, 0, S, S], fill=(250, 204, 21, 255))
    for k in range(-12, 16):
        x = k * 64
        sd.polygon([_p(x, 0), _p(x + 32, 0), _p(x + 32 - 512, 512), _p(x - 512, 512)], fill=(17, 17, 17, 255))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([_p(40, 30), _p(472, 462)], fill=255)
    d.ellipse([_p(22, 12), _p(490, 480)], fill=(185, 28, 28, 255))
    img.paste(stripes, (0, 0), mask)
    d.ellipse([_p(120, 100), _p(392, 372)], fill=(17, 17, 17, 255))
    d.ellipse([_p(132, 112), _p(380, 360)], fill=(250, 204, 21, 255))
    _trefoil(d, 256, 236, 118, (17, 17, 17, 255), (250, 204, 21, 255))
    _banner(img, 418, "DANGER", (185, 28, 28, 255), px=62, w=330)
    return _finish(img)


# --- fire (🔥) ---------------------------------------------------------------------------------------------------

_FLAME = (  # one closed outline of cubic segments (512 units): the tip, the right side, the base, a left tongue
    ((262, 30), (300, 120), (420, 190), (404, 330)),
    ((404, 330), (392, 430), (330, 478), (256, 478)),
    ((256, 478), (170, 478), (108, 420), (110, 330)),
    ((110, 330), (112, 262), (150, 220), (176, 196)),
    ((176, 196), (170, 250), (196, 280), (214, 262)),
    ((214, 262), (190, 180), (240, 110), (262, 30)),
)


def _flame(scale: float, cx: float = 256, base: float = 478) -> list:
    pts = []
    for seg in _FLAME:
        pts.extend(_bezier(*seg))
    return [_p(cx + (x - 256) * scale, base - (base - y) * scale) for x, y in pts]


def fire() -> Image.Image:
    img = _canvas()
    d = ImageDraw.Draw(img)
    d.polygon(_flame(1.0), fill=(220, 38, 38, 255))
    d.polygon(_flame(0.74, 262), fill=(249, 115, 22, 255))
    d.polygon(_flame(0.48, 266), fill=(250, 204, 21, 255))
    d.polygon(_flame(0.24, 268), fill=(254, 249, 195, 255))
    return _finish(img)


# --- nuclear blast -----------------------------------------------------------------------------------------------

def blast() -> Image.Image:
    img = _canvas()
    d = ImageDraw.Draw(img)
    # the flash behind the cloud: a pale star burst
    burst = []
    for i in range(32):
        a = math.pi * 2 * i / 32
        rr = 215 if i % 2 == 0 else 160
        burst.append(_p(256 + rr * math.cos(a), 215 + rr * 0.92 * math.sin(a)))
    d.polygon(burst, fill=(254, 240, 138, 255))
    dark, mid, light, hot = (120, 53, 15, 255), (234, 88, 12, 255), (251, 146, 60, 255), (254, 240, 138, 255)
    # ground cloud
    for x, y, r in [(120, 430, 62), (190, 445, 70), (256, 440, 78), (322, 445, 70), (392, 430, 62)]:
        d.ellipse([_p(x - r, y - r * 0.7), _p(x + r, y + r * 0.7)], fill=dark)
    for x, y, r in [(150, 425, 46), (256, 425, 60), (362, 425, 46)]:
        d.ellipse([_p(x - r, y - r * 0.6), _p(x + r, y + r * 0.6)], fill=mid)
    # stem
    d.polygon([_p(222, 420), _p(236, 240), _p(276, 240), _p(290, 420)], fill=mid)
    d.polygon([_p(240, 420), _p(248, 250), _p(264, 250), _p(272, 420)], fill=light)
    # ring around the stem
    d.ellipse([_p(176, 270), _p(336, 316)], outline=dark, width=12 * K)
    # cap
    for x, y, r in [(150, 190, 70), (210, 140, 80), (290, 135, 82), (362, 185, 72), (256, 205, 90)]:
        d.ellipse([_p(x - r, y - r), _p(x + r, y + r)], fill=dark)
    for x, y, r in [(160, 188, 56), (214, 142, 66), (288, 138, 68), (352, 184, 58), (256, 200, 74)]:
        d.ellipse([_p(x - r, y - r), _p(x + r, y + r)], fill=mid)
    for x, y, r in [(200, 170, 40), (256, 150, 52), (310, 168, 40)]:
        d.ellipse([_p(x - r, y - r), _p(x + r, y + r)], fill=light)
    d.ellipse([_p(228, 130), _p(284, 176)], fill=hot)
    _banner(img, 470, "STOP", (185, 28, 28, 255), px=50, w=200)
    return _finish(img, outline=12)


# --- sigh (😔) ---------------------------------------------------------------------------------------------------

def sigh() -> Image.Image:
    """[PL02] "Back at the starting amount": a downcast face breathing out, and SIGH."""
    img = _canvas()
    d = ImageDraw.Draw(img)
    ink = (66, 45, 20, 255)
    d.ellipse([_p(50, 24), _p(430, 404)], fill=(217, 158, 11, 255))
    d.ellipse([_p(60, 30), _p(420, 386)], fill=(250, 204, 21, 255))
    # brows raised in the middle
    d.line([_p(118, 154), _p(196, 126)], fill=ink, width=14 * K)
    d.line([_p(284, 126), _p(362, 154)], fill=ink, width=14 * K)
    # closed eyes, lids curved downwards
    for x in (160, 320):
        d.arc([_p(x - 40, 150), _p(x + 40, 210)], 20, 160, fill=ink, width=14 * K)
    # a small round mouth letting the breath out
    d.ellipse([_p(212, 268), _p(268, 326)], fill=ink)
    d.ellipse([_p(228, 292), _p(256, 316)], fill=(185, 78, 60, 255))
    # the breath: a pale cloud drifting down and to the right
    puffs = [(312, 322, 24), (352, 334, 34), (402, 328, 40), (446, 340, 30), (396, 358, 32)]
    for x, y, r in puffs:
        d.ellipse([_p(x - r - 6, y - r - 6), _p(x + r + 6, y + r + 6)], fill=(71, 105, 150, 255))
    for x, y, r in puffs:
        d.ellipse([_p(x - r, y - r), _p(x + r, y + r)], fill=(219, 234, 254, 255))
    _banner(img, 442, "SIGH", (71, 85, 105, 255), px=58, w=240)
    return _finish(img, outline=12)


# --- cry (😢) ----------------------------------------------------------------------------------------------------

def cry() -> Image.Image:
    """[LP01] "More than 2 lots": a sad face with a tear, and BROKEN PROMISE."""
    img = _canvas()
    d = ImageDraw.Draw(img)
    ink = (66, 45, 20, 255)
    d.ellipse([_p(66, 20), _p(446, 400)], fill=(217, 158, 11, 255))
    d.ellipse([_p(76, 26), _p(436, 382)], fill=(250, 204, 21, 255))
    # brows raised in the middle
    d.line([_p(140, 140), _p(214, 108)], fill=ink, width=14 * K)
    d.line([_p(298, 108), _p(372, 140)], fill=ink, width=14 * K)
    # open, wet eyes
    for x in (180, 332):
        d.ellipse([_p(x - 26, 156), _p(x + 26, 220)], fill=ink)
        d.ellipse([_p(x - 14, 166), _p(x + 6, 188)], fill=(255, 255, 255, 255))
        d.ellipse([_p(x + 2, 196), _p(x + 14, 208)], fill=(219, 234, 254, 255))
    # the mouth, turned down
    d.arc([_p(196, 278), _p(316, 374)], 200, 340, fill=ink, width=14 * K)
    # one tear from the left eye: a drop with its light
    d.polygon([_p(*q) for q in (*_bezier((160, 222), (152, 262), (128, 284), (128, 316)),
                                *_bezier((128, 316), (128, 362), (192, 362), (192, 316)),
                                *_bezier((192, 316), (192, 284), (168, 262), (160, 222)))], fill=(37, 99, 235, 255))
    d.polygon([_p(*q) for q in (*_bezier((160, 240), (154, 270), (137, 290), (137, 316)),
                                *_bezier((137, 316), (137, 350), (183, 350), (183, 316)),
                                *_bezier((183, 316), (183, 290), (166, 270), (160, 240)))], fill=(96, 165, 250, 255))
    d.ellipse([_p(146, 304), _p(158, 326)], fill=(219, 234, 254, 255))
    _banner(img, 442, "BROKEN PROMISE", (185, 28, 28, 255), px=40, w=400)
    return _finish(img, outline=12)


STICKERS = {
    "partner-confetti.webp": confetti,
    "partner-radiation.webp": radiation,
    "partner-danger.webp": danger,
    "partner-fire.webp": fire,
    "partner-blast.webp": blast,
    "partner-sigh.webp": sigh,
    "partner-cry.webp": cry,
}


def main(argv: list) -> int:
    out = Path(argv[1]) if len(argv) > 1 else OUT
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in STICKERS.items():
        path = out / name
        draw().save(path, "WEBP", lossless=True, method=6)
        size = path.stat().st_size
        if size > 512 * 1024:
            raise SystemExit(f"{name} is {size} bytes, over Telegram's 512 KB sticker limit")
        print(f"{path} {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

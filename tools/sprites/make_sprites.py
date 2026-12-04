"""Draw 32x32 one-colour weather sprites, preview them as ASCII, and emit C arrays (XBM order)."""
import sys
from PIL import Image, ImageDraw

W = H = 32


def new():
    return Image.new("1", (W, H), 0)


def cloud(dr, top=5, shift=0):
    """Filled cloud. Body spans about x 2..29, y top..top+13."""
    y = top
    dr.ellipse([2 + shift, y + 6, 12 + shift, y + 15], fill=1)       # left bump
    dr.ellipse([8 + shift, y + 1, 21 + shift, y + 13], fill=1)       # big middle bump
    dr.ellipse([16 + shift, y + 4, 29 + shift, y + 15], fill=1)      # right bump
    dr.rectangle([8 + shift, y + 9, 23 + shift, y + 15], fill=1)     # flat base


def snowflake(dr, cx, cy, r=3):
    dr.line([cx - r, cy, cx + r, cy], fill=1)
    dr.line([cx, cy - r, cx, cy + r], fill=1)
    dr.line([cx - 2, cy - 2, cx + 2, cy + 2], fill=1)
    dr.line([cx - 2, cy + 2, cx + 2, cy - 2], fill=1)


def sprite_snow():
    im = new(); dr = ImageDraw.Draw(im)
    cloud(dr, top=2)
    for cx, cy in [(8, 24), (16, 28), (24, 24)]:
        snowflake(dr, cx, cy, 3)
    return im


def sprite_thunder():
    im = new(); dr = ImageDraw.Draw(im)
    cloud(dr, top=1)
    # lightning bolt: cut a dark outline out of the cloud edge, then fill the bolt
    bolt = [(19, 11), (11, 22), (16, 22), (13, 31), (24, 18), (18, 18), (22, 11)]
    halo = ImageDraw.Draw(im)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            halo.polygon([(x + dx, y + dy) for x, y in bolt], fill=0)
    dr.polygon(bolt, fill=1)
    return im


def sprite_fog():
    im = new(); dr = ImageDraw.Draw(im)
    cloud(dr, top=1)
    for y, (x0, x1) in zip([20, 24, 28], [(4, 27), (8, 30), (3, 22)]):
        dr.rectangle([x0, y, x1, y + 1], fill=1)
    return im


def sprite_drizzle():
    im = new(); dr = ImageDraw.Draw(im)
    cloud(dr, top=2)
    for x, y in [(8, 21), (15, 24), (22, 21), (11, 28), (19, 28)]:
        dr.line([x, y, x, y + 2], fill=1)
    return im


def sprite_rain_heavy():
    im = new(); dr = ImageDraw.Draw(im)
    cloud(dr, top=2)
    for x in (6, 12, 18, 24):
        dr.line([x + 2, 20, x, 25], fill=1)
        dr.line([x + 2, 26, x, 31], fill=1)
    return im


def sprite_night_partly():
    im = new(); dr = ImageDraw.Draw(im)
    # crescent moon, upper left
    dr.ellipse([1, 1, 15, 15], fill=1)
    dr.ellipse([5, -2, 19, 12], fill=0)
    # cloud in front, with a gap so the moon reads as behind it
    dr.ellipse([3, 10, 28, 33], fill=0)
    cloud(dr, top=12, shift=0)
    return im


def rays(dr, cx, cy, r0, r1):
    import math
    for k in range(8):
        a = k * math.pi / 4
        x0, y0 = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
        x1, y1 = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        dr.line([round(x0), round(y0), round(x1), round(y1)], fill=1, width=2)


def sprite_sun():
    im = new(); dr = ImageDraw.Draw(im)
    dr.ellipse([10, 10, 22, 22], fill=1)
    rays(dr, 16, 16, 9, 13)
    return im


def sprite_moon():
    im = new(); dr = ImageDraw.Draw(im)
    dr.ellipse([4, 3, 28, 29], fill=1)
    dr.ellipse([11, -2, 35, 24], fill=0)
    return im


def sprite_cloud():
    im = new(); dr = ImageDraw.Draw(im)
    dr.ellipse([2, 11, 12, 24], fill=1)
    dr.ellipse([7, 3, 21, 19], fill=1)
    dr.ellipse([15, 8, 29, 24], fill=1)
    dr.rectangle([7, 15, 24, 24], fill=1)
    return im


def sprite_partly_day():
    im = new(); dr = ImageDraw.Draw(im)
    dr.ellipse([5, 4, 15, 14], fill=1)
    rays(dr, 10, 9, 7, 10)
    dr.ellipse([3, 11, 28, 33], fill=0)
    cloud(dr, top=12)
    return im


def sprite_sunset():
    import math
    im = new(); dr = ImageDraw.Draw(im)
    cx, cy = 16, 20
    dr.pieslice([cx - 8, cy - 8, cx + 8, cy + 8], 180, 360, fill=1)
    for deg in (210, 240, 270, 300, 330):    # five rays fanned over the top half
        a = math.radians(deg)
        x0, y0 = cx + 11 * math.cos(a), cy + 11 * math.sin(a)
        x1, y1 = cx + 14 * math.cos(a), cy + 14 * math.sin(a)
        dr.line([round(x0), round(y0), round(x1), round(y1)], fill=1, width=2)
    dr.rectangle([3, 21, 28, 22], fill=1)    # horizon
    dr.rectangle([8, 25, 23, 26], fill=1)    # reflection lines
    dr.rectangle([12, 29, 19, 30], fill=1)
    return im

SPRITES = [
    ("sunset", sprite_sunset),
    ("sun", sprite_sun),
    ("moon", sprite_moon),
    ("cloud", sprite_cloud),
    ("partly_day", sprite_partly_day),
    ("snow", sprite_snow),
    ("thunder", sprite_thunder),
    ("fog", sprite_fog),
    ("drizzle", sprite_drizzle),
    ("rain", sprite_rain_heavy),
    ("night_partly", sprite_night_partly),
]


def arrow_bitmaps():
    import math
    SS = 10
    out = []
    for k in range(8):
        ang = math.radians(k * 45)
        ux, uy = math.sin(ang), -math.cos(ang)       # direction the arrow points
        px_, py_ = -uy, ux                           # perpendicular
        big = Image.new("L", (9 * SS, 9 * SS), 0); dr = ImageDraw.Draw(big)
        c = 4.5 * SS
        tail = (c - 3.6 * SS * ux, c - 3.6 * SS * uy)
        neck = (c + 0.6 * SS * ux, c + 0.6 * SS * uy)
        tip = (c + 4.3 * SS * ux, c + 4.3 * SS * uy)
        base = (c + 0.4 * SS * ux, c + 0.4 * SS * uy)
        dr.line([tail, neck], fill=255, width=int(1.3 * SS))
        w = 2.5 * SS
        dr.polygon([tip, (base[0] + w * px_, base[1] + w * py_), (base[0] - w * px_, base[1] - w * py_)], fill=255)
        small = big.resize((9, 9), Image.BOX).point(lambda v: 255 if v >= 110 else 0).convert("1")
        out.append(small)
    return out

def centred(im):
    px = im.load()
    pts = [(x, y) for y in range(H) for x in range(W) if px[x, y]]
    x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts)
    y0 = min(p[1] for p in pts); y1 = max(p[1] for p in pts)
    dx = (W - 1 - (x1 - x0)) // 2 - x0
    dy = (H - 1 - (y1 - y0)) // 2 - y0
    out = new()
    for x, y in pts:
        out.putpixel((x + dx, y + dy), 1)
    return out


def ascii_art(im):
    px = im.load()
    return "\n".join("".join("#" if px[x, y] else "." for x in range(W)) for y in range(H))


def xbm_bytes(im):
    px = im.load()
    out = []
    for y in range(H):
        for bx in range(W // 8):
            v = 0
            for b in range(8):
                if px[bx * 8 + b, y]:
                    v |= 1 << b     # XBM: least significant bit is the leftmost pixel
            out.append(v)
    return out


def xbm9(im):
    px = im.load(); out = []
    for y in range(9):
        for bx in range(2):
            v = 0
            for b in range(8):
                x = bx * 8 + b
                if x < 9 and px[x, y]: v |= 1 << b
            out.append(v)
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "arrows":
        for k, im in enumerate(arrow_bitmaps()):
            px = im.load()
            print(f"--- arrow {k} (bearing {k*45}) ---")
            print("\n".join("".join("#" if px[x, y] else "." for x in range(9)) for y in range(9)))
    elif mode == "arrowsc":
        print("static const unsigned char ARROWS[8][18] PROGMEM = {")
        for im in arrow_bitmaps():
            print("  {" + ", ".join(f"0x{b:02X}" for b in xbm9(im)) + "},")
        print("};")
    elif mode == "preview":
        for name, fn in SPRITES:
            print(f"--- {name} ---")
            print(ascii_art(centred(fn())))
    else:
        for name, fn in SPRITES:
            data = xbm_bytes(centred(fn()))
            print(f"static const unsigned char ICON_{name.upper()}[] PROGMEM = {{")
            for i in range(0, len(data), 16):
                print("  " + ", ".join(f"0x{b:02X}" for b in data[i:i + 16]) + ",")
            print("};")

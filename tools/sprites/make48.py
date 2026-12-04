"""Render the weather sprites at 48x48 (1.5x): draw at 3x on a 96x96 canvas with the same
drawing code, shrink with area averaging, threshold, centre, and emit XBM arrays."""
import sys, types
from PIL import Image, ImageDraw
import make_sprites as ms

K = 3; BIG = 32 * K; OUT = 48

class SD:
    def __init__(s, im): s.d = ImageDraw.Draw(im)
    def _box(s, xy):
        x0, y0, x1, y1 = xy
        return [x0 * K, y0 * K, (x1 + 1) * K - 1, (y1 + 1) * K - 1]
    def ellipse(s, xy, fill=None): s.d.ellipse(s._box(xy), fill=fill)
    def rectangle(s, xy, fill=None): s.d.rectangle(s._box(xy), fill=fill)
    def pieslice(s, xy, a0, a1, fill=None): s.d.pieslice(s._box(xy), a0, a1, fill=fill)
    def line(s, pts, fill=None, width=1):
        c = [(v + 0.5) * K for v in pts]
        s.d.line(c, fill=fill, width=max(1, int(round(width * K))))
    def polygon(s, pts, fill=None): s.d.polygon([((x + 0.5) * K, (y + 0.5) * K) for x, y in pts], fill=fill)

ms.new = lambda: Image.new("1", (BIG, BIG), 0)
ms.ImageDraw = types.SimpleNamespace(Draw=SD)

def shrink(im):
    g = im.convert("L").resize((OUT, OUT), Image.BOX)
    return g.point(lambda v: 255 if v >= 128 else 0).convert("1")

def centred48(im):
    px = im.load()
    pts = [(x, y) for y in range(OUT) for x in range(OUT) if px[x, y]]
    x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts)
    y0 = min(p[1] for p in pts); y1 = max(p[1] for p in pts)
    dx = (OUT - 1 - (x1 - x0)) // 2 - x0; dy = (OUT - 1 - (y1 - y0)) // 2 - y0
    out = Image.new("1", (OUT, OUT), 0)
    for x, y in pts: out.putpixel((x + dx, y + dy), 1)
    return out, (x1 - x0 + 1, y1 - y0 + 1)

def xbm48(im):
    px = im.load(); out = []
    for y in range(OUT):
        for bx in range(OUT // 8):
            v = 0
            for b in range(8):
                if px[bx * 8 + b, y]: v |= 1 << b
            out.append(v)
    return out

mode = sys.argv[1] if len(sys.argv) > 1 else "c"
for name, fn in ms.SPRITES:
    im, size = centred48(shrink(fn()))
    if mode == "preview":
        print(f"--- {name} {size[0]}x{size[1]} ---")
        px = im.load()
        print("\n".join("".join("#" if px[x, y] else "." for x in range(OUT)) for y in range(OUT)))
    elif mode == "sizes":
        print(f"{name:13s} {size[0]}x{size[1]}")
    else:
        data = xbm48(im)
        print(f"static const unsigned char ICON48_{name.upper()}[] PROGMEM = {{")
        for i in range(0, len(data), 16):
            print("  " + ", ".join(f"0x{b:02X}" for b in data[i:i + 16]) + ",")
        print("};")

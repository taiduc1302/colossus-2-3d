"""YouTube thumbnail 1280x720: one camera, before | after wipe, two year tags and one big line.

python tools/thumb_before_after.py <before.png> <after.png> <out.png> [--split 0.46] [--y0 0.18] [--big "20 MONTHS"] [--left 2025] [--right 2026] [--small ""]
The stills come from tools/before_after_stills.py (3D view = left 64% of the frame, the sheet panel is cut off)."""
import argparse
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

p = argparse.ArgumentParser(); p.add_argument("before"); p.add_argument("after"); p.add_argument("out")
p.add_argument("--split", type=float, default=0.46); p.add_argument("--slant", type=float, default=0.06)
p.add_argument("--y0", type=float, default=0.18); p.add_argument("--view", type=float, default=0.64)
p.add_argument("--big", default="20 MONTHS"); p.add_argument("--left", default="2025"); p.add_argument("--right", default="2026"); p.add_argument("--small", default="")
o = p.parse_args()
W, H = 1280, 720; YEL, WHITE, INK = (255, 210, 64), (255, 255, 255), (8, 12, 20)


def F(style, size):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", size); f.set_variation_by_name(style); return f


def frame(path):
    im = Image.open(path).convert("RGB"); vw = int(im.width * o.view); h = int(vw * 9 / 16); y = int((im.height - h) * o.y0 / 0.5 * 0.5) if o.y0 <= 1 else 0
    y = min(max(0, int(im.height * o.y0)), im.height - h)
    im = im.crop((0, y, vw, y + h)).resize((W, H), Image.LANCZOS)
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.08)


a, b = frame(o.before), frame(o.after)
mask = Image.new("L", (W, H), 0); x0, x1 = W * (o.split + o.slant), W * (o.split - o.slant)       # top x, bottom x of the wipe line
ImageDraw.Draw(mask).polygon([(x0, 0), (W, 0), (W, H), (x1, H)], fill=255)
im = Image.composite(b, a, mask)
d = ImageDraw.Draw(im); d.line([(x0, -4), (x1, H + 4)], fill=YEL, width=10)

# soft dark band under the big line, for contrast on both halves
band = Image.new("L", (W, H), 0); bd = ImageDraw.Draw(band)
for yy in range(H):
    k = max(0.0, (yy - H * 0.52) / (H * 0.48)); bd.line([(0, yy), (W, yy)], fill=int(205 * min(1, k) ** 1.3))
im = Image.composite(Image.new("RGB", (W, H), INK), im, band)


def shadowed(im, xy, s, font, fill, anchor="la", blur=9, off=(4, 6)):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + off[0], xy[1] + off[1]), s, font=font, fill=(0, 0, 0, 220), anchor=anchor)
    out = Image.alpha_composite(im.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(out).text(xy, s, font=font, fill=fill, anchor=anchor); return out.convert("RGB")


def tag(im, xy, s, size, anchor_right=False):
    f = F("Bold Condensed", size); w = f.getlength(s); pad = size * 0.32; x = xy[0] - w - 2 * pad if anchor_right else xy[0]
    d = ImageDraw.Draw(im); d.rounded_rectangle([x, xy[1], x + w + 2 * pad, xy[1] + size * 1.12], radius=int(size * 0.18), fill=INK)
    d.text((x + pad, xy[1] - size * 0.06), s, font=f, fill=WHITE)


tag(im, (34, 30), o.left, 96); tag(im, (W - 34, 30), o.right, 96, anchor_right=True)
f = F("Bold Condensed", 190); im = shadowed(im, (W / 2, H - 26), o.big, f, YEL, anchor="ms")
if o.small:
    im = shadowed(im, (W / 2, H - 228), o.small, F("Bold SemiCondensed", 44), WHITE, anchor="ms", blur=6, off=(2, 3))
im.save(o.out); print("saved", o.out, im.size)

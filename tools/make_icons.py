"""Render the app icon PNGs (192/512/180) matching icon.svg with Pillow."""
from PIL import Image, ImageDraw

S = 2048  # supersampled canvas (4x the 512 viewBox)
K = S / 512.0


def p(x, y):
    return (x * K, y * K)


def cubic(p0, p1, p2, p3, n=64):
    pts = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def lerp(c1, c2, t):
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))


def gradient(size, c1, c2):
    # diagonal linear gradient
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            px[x, y] = lerp(c1, c2, t)
    return img


# Background gradient inside rounded rect
bg = gradient(S, (11, 27, 58), (29, 78, 216))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=112 * K, fill=255)
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
img.paste(bg, (0, 0), mask)
d = ImageDraw.Draw(img)

# Shield (white -> light blue gradient): build polygon path in viewBox units
shield_vb = [(256, 74), (412, 132), (412, 250)]
shield_vb += cubic((412, 250), (412, 344), (350, 418), (256, 446))
shield_vb += cubic((256, 446), (162, 418), (100, 344), (100, 250))
shield_vb += [(100, 132)]
sk = [(x * K, y * K) for x, y in shield_vb]

shield_mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(shield_mask).polygon(sk, fill=255)
shield_fill = gradient(S, (255, 255, 255), (191, 219, 254))
img.paste(shield_fill, (0, 0), shield_mask)
d = ImageDraw.Draw(img)

# Camera body (rounded rectangle) + top bump
blue = (29, 78, 216)
d.rounded_rectangle([154 * K, 214 * K, 358 * K, 350 * K], radius=22 * K, fill=blue)
d.polygon([p(210, 214), p(224, 188), p(288, 188), p(302, 214)], fill=blue)

# Lens
cx, cy = p(256, 282)
d.ellipse([cx - 44 * K, cy - 44 * K, cx + 44 * K, cy + 44 * K], fill=(219, 234, 254))
d.ellipse([cx - 24 * K, cy - 24 * K, cx + 24 * K, cy + 24 * K], fill=blue)
d.ellipse([cx - 9 * K, cy - 9 * K, cx + 9 * K, cy + 9 * K], fill=(239, 246, 255))

out_dir = __file__.rsplit("/tools/", 1)[0]
for name, size in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180)):
    resized = img.resize((size, size), Image.LANCZOS)
    resized.save(f"{out_dir}/{name}", optimize=True)
    print("wrote", name)

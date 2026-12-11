"""Draws a breaking wave with Pillow, then maps coverage to ASCII density."""
import math
from PIL import Image, ImageDraw

COLS, ROWS = 64, 20
CW, CH = 6, 12                      # pixels per character cell (chars are ~2x taller than wide)
W, H = COLS * CW, ROWS * CH
img = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(img)

# Wave body: a crescent whose tip curls down and back into the tube.
cx, cy, R = 205, 150, 112
d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
d.ellipse([cx - 52 + 22, cy - 52 + 8, cx + 52 + 22, cy + 52 + 8], fill=0)   # hollow tube
d.polygon([(cx + 10, cy + 20), (W, cy - 40), (W, H), (cx - 20, H)], fill=0)  # open the face
d.rectangle([0, 0, W, 34], fill=0)                                           # trim the top
d.polygon([(0, 0), (cx - R + 30, 0), (cx - R - 10, H), (0, H)], fill=0)       # trim the back

# The lip hangs over and curls down into the tube.
d.arc([cx - 52 + 22, cy - 52 + 8, cx + 52 + 22, cy + 52 + 8], start=-75, end=25, fill=235, width=15)
d.ellipse([cx + 62, cy + 2, cx + 80, cy + 20], fill=210)

# Claws of foam along the crest, reaching forward.
for i in range(9):
    a = math.radians(-115 + i * 14)
    x = cx + (R + 6) * math.cos(a)
    y = cy + (R + 6) * math.sin(a)
    r = 9 - abs(i - 6) * 0.9
    if y > 30:
        d.ellipse([x - r, y - r, x + r, y + r], fill=200)
        d.ellipse([x + r * 0.6 - r * .55, y + r * 1.3 - r * .55, x + r * 0.6 + r * .55, y + r * 1.3 + r * .55], fill=150)

# Spray drifting off the lip.
for i, (x, y, r) in enumerate([(318, 70, 4), (332, 82, 3), (344, 64, 2.5), (326, 52, 2), (352, 92, 2), (300, 56, 2.5)]):
    d.ellipse([x - r, y - r, x + r, y + r], fill=170)

# Sea: layered swells along the bottom.
for k, (y0, amp, ph, val) in enumerate([(206, 6, 0.0, 120), (218, 5, 1.7, 170), (230, 4, 3.1, 220)]):
    pts = [(x, y0 + amp * math.sin(x / 18 + ph)) for x in range(0, W + 1, 3)]
    d.polygon(pts + [(W, H), (0, H)], fill=val)

# Bands that follow the curl, like the lines in a woodblock wave.
px = img.load()
for y in range(H):
    for x in range(W):
        if px[x, y] and y < 200:
            dist = math.hypot(x - cx, y - cy)
            px[x, y] = int(px[x, y] * (0.62 + 0.38 * math.cos(dist / 5.2)))

RAMP = " .:-=+*#%@"
out = []
for r in range(ROWS):
    line = ""
    for c in range(COLS):
        box = img.crop((c * CW, r * CH, (c + 1) * CW, (r + 1) * CH))
        v = sum(box.get_flattened_data()) / (CW * CH * 255)
        line += RAMP[min(len(RAMP) - 1, int(v * (len(RAMP) - 1) + 0.25))]
    out.append(line.rstrip())
open("wave.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))

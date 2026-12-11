"""Writes the website's ocean-spray background: python make_sea.py <out.svg>"""
import importlib.util
import random
import sys
from pathlib import Path

out = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("assets", Path(__file__).with_name("make_assets.py"))
assets = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0], str(out.parent / "_unused")]
spec.loader.exec_module(assets)

w, h = 1600, 900
rng = random.Random(7)
curves = [(560, 60, 0.008, 0.4, 20, -0.22), (700, 50, 0.010, 2.1, 16, -0.18), (420, 64, 0.007, 3.6, 22, -0.20),
          (840, 44, 0.011, 1.2, 16, -0.24), (300, 50, 0.009, 5.0, 18, -0.14)]
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice">
<style>.tw{{animation:tw 7s ease-in-out infinite}} .tw1{{animation-delay:-2.3s}} .tw2{{animation-delay:-4.6s}} @keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.35}}}} @media (prefers-reduced-motion: reduce){{.tw{{animation:none}}}}</style>
{assets.spray(rng, w, h, curves, 9000)}
</svg>'''
out.write_text(svg, encoding="utf8")
print("wrote", out, len(svg) // 1024, "KB")

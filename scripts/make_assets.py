"""Generates the profile README's SVG assets: banner, section headers, project cards, footer.

Usage: python make_assets.py <out_dir>
"""
import math
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).parent

MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
ICE = ["#f0f9ff", "#e0f2fe", "#bae6fd", "#7dd3fc", "#93c5fd"]

TAGLINES = [
    "I read the docs so you don't have to.",
    "Curious about everything. Shipping some of it.",
    "Python, AI and real data. No mockups.",
]


def spray(rng, w, h, curves, n, rmax=1.6):
    """Foam: particles hugging diagonal swells, flung up off each crest, in 3 twinkling groups.

    Each curve is (base, amp, freq, phase, spread, slope): y = base + slope*x + amp*sin(freq*x + phase).
    """
    groups = [[], [], []]
    streaks = []
    for base, amp, freq, phase, spread, slope in curves:
        pts = " ".join(f"{x},{base + slope * x + amp * math.sin(x * freq + phase):.1f}" for x in range(-20, w + 21, 12))
        streaks.append(f'<polyline points="{pts}" fill="none" stroke="#bae6fd" stroke-width="1" opacity=".10"/>')
        pts2 = " ".join(f"{x},{base + 9 + slope * x + amp * .9 * math.sin(x * freq + phase + .2):.1f}" for x in range(-20, w + 21, 12))
        streaks.append(f'<polyline points="{pts2}" fill="none" stroke="#7dd3fc" stroke-width=".8" opacity=".07"/>')
    for _ in range(n):
        base, amp, freq, phase, spread, slope = rng.choice(curves)
        x = rng.uniform(-20, w + 20)
        crest = math.sin(x * freq + phase)
        y = base + slope * x + amp * crest
        lift = max(crest, 0)
        if crest > 0.45 and rng.random() < 0.62:           # spray flung off the crest
            x += rng.expovariate(1 / 16)
            y -= rng.expovariate(1 / (10 + 40 * lift))
        else:
            y += rng.gauss(0, spread * (0.3 + 0.7 * lift))
        if not -10 < y < h + 10:
            continue
        r = rng.uniform(0.3, rmax) * (1.35 if crest > 0.6 else 1)
        op = min(1, rng.uniform(0.2, 1) * (0.35 + 0.75 * lift))
        groups[rng.randrange(3)].append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{rng.choice(ICE)}" opacity="{op:.2f}"/>'
        )
    return "".join(streaks) + "".join(
        f'<g class="tw tw{i}">{"".join(g)}</g>' for i, g in enumerate(groups)
    )


def banner():
    w, h = 1200, 470
    rng = random.Random(42)
    curves = [
        (360, 46, 0.011, 0.4, 16, -0.17),
        (440, 38, 0.014, 2.1, 12, -0.12),
        (250, 52, 0.009, 3.6, 18, -0.15),
        (150, 40, 0.012, 5.0, 14, -0.10),
        (520, 34, 0.010, 1.2, 14, -0.20),
    ]
    particles = spray(rng, w, h, curves, 8500)
    crest_glow = ""
    for base, amp, freq, phase, spread, slope in curves:
        k = 0
        while True:
            x = ((math.pi / 2 - phase) + 2 * math.pi * k) / freq
            k += 1
            if x > w + 40:
                break
            if x < -40:
                continue
            y = base + slope * x + amp - 8
            crest_glow += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="46" ry="14" fill="#e0f2fe" opacity=".10" filter="url(#soft)"/>'
    glows = "".join(
        f'<circle cx="{rng.uniform(0, w):.0f}" cy="{rng.uniform(80, h):.0f}" r="{rng.uniform(30, 90):.0f}" fill="#38bdf8" opacity="{rng.uniform(0.04, 0.09):.2f}" filter="url(#blur)"/>'
        for _ in range(9)
    )

    wave = (HERE / "wave.txt").read_text().rstrip("\n").split("\n")
    tx, ty, tw = 290, 34, 620
    lh = 11.4
    ax = tx + (tw - max(len(l) for l in wave) * 5.65) / 2
    art_top = ty + 74
    art = "".join(
        f'<tspan x="{ax:.0f}" y="{art_top + i * lh:.1f}">{escape(line)}</tspan>' for i, line in enumerate(wave)
    )
    after = art_top + len(wave) * lh + 24
    th = after + 92 - ty

    tags = "".join(
        f'<text class="tag t{i}" x="{tx + 26}" y="{after + 66:.1f}">{escape(t)}</text>' for i, t in enumerate(TAGLINES)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Terminal window over a midnight ocean: whoami s4239994. {escape(TAGLINES[0])}">
<defs>
  <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#03060c"/><stop offset=".55" stop-color="#071223"/><stop offset="1" stop-color="#0b1b33"/>
  </linearGradient>
  <linearGradient id="ink" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#e0f2fe"/><stop offset=".6" stop-color="#7dd3fc"/><stop offset="1" stop-color="#60a5fa"/>
  </linearGradient>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
  <filter id="soft" x="-50%" y="-80%" width="200%" height="260%"><feGaussianBlur stdDeviation="9"/></filter>
  <filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="18" stdDeviation="22" flood-color="#000" flood-opacity=".6"/></filter>
  <clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>
</defs>
<style>
  .tw{{animation:tw 6s ease-in-out infinite}} .tw1{{animation-delay:-2s}} .tw2{{animation-delay:-4s}}
  @keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
  .mono{{font-family:{MONO}}}
  .art{{font-size:10.2px;fill:url(#ink);white-space:pre}}
  .p{{fill:#7dd3fc}} .cmd{{fill:#e2e8f0}} .dim{{fill:#64748b}} .who{{fill:#f8fafc;font-weight:700}}
  .tag{{font-family:{MONO};font-size:16px;fill:#bae6fd;opacity:0;animation:cyc 12s infinite}}
  .t0{{animation-delay:-.6s}} .t1{{animation-delay:3.4s}} .t2{{animation-delay:7.4s}}
  @keyframes cyc{{0%{{opacity:0}}4%,30%{{opacity:1}}34%,100%{{opacity:0}}}}
  .cur{{animation:blink 1.1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}
  @media (prefers-reduced-motion: reduce){{.tw,.cur{{animation:none}} .tag{{animation:none}} .t0{{opacity:1}}}}
</style>
<g clip-path="url(#frame)">
  <rect width="{w}" height="{h}" fill="url(#sea)"/>
  {glows}
  {crest_glow}
  {particles}
</g>
<g filter="url(#shadow)">
  <rect x="{tx}" y="{ty}" width="{tw}" height="{th:.0f}" rx="12" fill="#0a0f1a" fill-opacity=".94" stroke="#1e293b"/>
</g>
<rect x="{tx}" y="{ty}" width="{tw}" height="34" rx="12" fill="#111827"/>
<rect x="{tx}" y="{ty + 22}" width="{tw}" height="12" fill="#111827"/>
<line x1="{tx}" y1="{ty + 34}" x2="{tx + tw}" y2="{ty + 34}" stroke="#1e293b"/>
<circle cx="{tx + 20}" cy="{ty + 17}" r="6" fill="#ff5f57"/><circle cx="{tx + 40}" cy="{ty + 17}" r="6" fill="#febc2e"/><circle cx="{tx + 60}" cy="{ty + 17}" r="6" fill="#28c840"/>
<text class="mono dim" x="{tx + tw / 2}" y="{ty + 21}" text-anchor="middle" font-size="12">s4239994@sea: ~</text>
<text class="mono" font-size="13" x="{tx + 26}" y="{ty + 58}"><tspan class="p">~ ❯</tspan><tspan class="cmd"> cat art/wave.txt</tspan></text>
<text class="mono art" xml:space="preserve">{art}</text>
<text class="mono" font-size="13" x="{tx + 26}" y="{after:.1f}"><tspan class="p">~ ❯</tspan><tspan class="cmd"> whoami</tspan></text>
<text class="mono who" font-size="15" x="{tx + 26}" y="{after + 21:.1f}">s4239994 <tspan class="dim" font-weight="400">· Python dev · Melbourne</tspan></text>
<text class="mono" font-size="13" x="{tx + 26}" y="{after + 45:.1f}"><tspan class="p">~ ❯</tspan><tspan class="cmd"> cat motto.txt</tspan></text>
{tags}
<rect class="cur" x="{tx + tw - 40}" y="{after + 54:.1f}" width="9" height="16" fill="#7dd3fc"/>
</svg>'''


def header(slug, label, comment):
    w, h = 900, 64
    rng = random.Random(slug)
    dots = "".join(
        f'<circle cx="{rng.uniform(380, w):.1f}" cy="{32 + 10 * math.sin(i / 9) + rng.gauss(0, 5):.1f}" r="{rng.uniform(.4, 1.5):.2f}" fill="{rng.choice(ICE)}" opacity="{rng.uniform(.2, .8):.2f}"/>'
        for i in range(160)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#0284c7"/><stop offset="1" stop-color="#7c3aed"/></linearGradient></defs>
<style>
  text{{font-family:{MONO}}} .p{{fill:#0284c7}} .l{{fill:#0f172a;font-weight:700}} .c{{fill:#64748b}}
  @media (prefers-color-scheme: dark){{.p{{fill:#7dd3fc}} .l{{fill:#f1f5f9}} .c{{fill:#94a3b8}}}}
  .cur{{animation:b 1.1s steps(1) infinite}} @keyframes b{{50%{{opacity:0}}}}
</style>
<text x="2" y="38" font-size="22"><tspan class="p">❯ </tspan><tspan class="l">{escape(label)}</tspan><tspan class="c" font-size="15">  {escape(comment)}</tspan></text>
<g opacity=".9">{dots}</g>
<rect x="0" y="56" width="{w}" height="2" rx="1" fill="url(#g)" opacity=".55"/>
</svg>'''


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > width:
            lines.append(cur)
            cur = wd
        else:
            cur = f"{cur} {wd}".strip()
    return lines + [cur]


def card(slug, title, kind, desc, chips, accent):
    w, h = 420, 190
    rng = random.Random(slug)
    dots = "".join(
        f'<circle cx="{rng.uniform(250, w - 6):.1f}" cy="{18 + 14 * math.sin(i / 7) + rng.gauss(0, 7):.1f}" r="{rng.uniform(.4, 1.4):.2f}" fill="{rng.choice(ICE)}" opacity="{rng.uniform(.15, .7):.2f}"/>'
        for i in range(70)
    )
    lines = "".join(
        f'<text x="22" y="{98 + i * 19}" class="d">{escape(l)}</text>' for i, l in enumerate(wrap(desc, 57)[:3])
    )
    x = 22
    chip_svg = ""
    for c in chips:
        cw = 7.4 * len(c) + 18
        chip_svg += f'<rect x="{x}" y="152" width="{cw:.0f}" height="22" rx="6" fill="#111c30" stroke="#1f2d47"/><text x="{x + cw / 2:.1f}" y="167" class="chip" text-anchor="middle">{escape(c)}</text>'
        x += cw + 7
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}: {escape(desc)}">
<defs>
  <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset=".5" stop-color="#1e293b"/><stop offset="1" stop-color="#1e293b"/></linearGradient>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1424"/><stop offset="1" stop-color="#070c16"/></linearGradient>
</defs>
<style>
  .k{{font-family:{MONO};font-size:11px;letter-spacing:1.5px;fill:{accent}}}
  .t{{font-family:{SANS};font-size:22px;font-weight:700;fill:#f8fafc}}
  .d{{font-family:{SANS};font-size:13.5px;fill:#a5b4c8}}
  .chip{{font-family:{MONO};font-size:11.5px;fill:#cbd5e1}}
</style>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="url(#bg)" stroke="url(#bd)" stroke-width="1.5"/>
{dots}
<text x="22" y="36" class="k">{escape(kind.upper())}</text>
<text x="22" y="68" class="t">{escape(title)}</text>
{lines}
{chip_svg}
</svg>'''


def footer():
    w, h = 1200, 120
    layers = [
        (40, 18, "#0c4a6e", 0.55, 14),
        (58, 14, "#0369a1", 0.6, 10),
        (76, 11, "#38bdf8", 0.35, 7),
    ]
    paths = ""
    for i, (y0, amp, col, op, dur) in enumerate(layers):
        pts = " ".join(f"L{x},{y0 + amp * math.sin(x / 95 + i):.1f}" for x in range(0, 2 * w + 1, 20))
        paths += f'<path class="w w{i}" d="M0,{y0} {pts} L{2 * w},{h} L0,{h} Z" fill="{col}" opacity="{op}" style="animation-duration:{dur}s"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img" aria-label="">
<style>
  .w{{animation:drift linear infinite}} .w1{{animation-direction:reverse}}
  @keyframes drift{{from{{transform:translateX(0)}}to{{transform:translateX(-{w}px)}}}}
  @media (prefers-reduced-motion: reduce){{.w{{animation:none}}}}
</style>
<rect y="92" width="{w}" height="28" fill="#082f49"/>
{paths}
</svg>'''


PROJECTS = [
    ("signal-engine", "Signal Engine", "AI · lead enrichment",
     "Scores companies on real public signals from their homepages, then drafts a personalised outreach opener, streamed live.",
     ["Python", "Streamlit", "Claude API"], "#38bdf8"),
    ("resume-screener", "Resume Screener", "NLP · matching",
     "Exact and semantic skill matching between a resume and a job description, with an interactive concept graph.",
     ["spaCy", "embeddings", "NetworkX"], "#a78bfa"),
    ("uvos", "uvos", "live data · health",
     "Live ARPANSA UV readings plus dermatology maths: minutes until you burn, for your skin, in your city.",
     ["Streamlit", "SQLite", "Claude API"], "#fbbf24"),
    ("support-bot", "Support Bot", "local LLM · chat",
     "Support chatbot on a free local model, with sentiment detection and a hand-off to a human when it matters.",
     ["Ollama", "Streamlit", "Pydantic"], "#34d399"),
    ("voice-meeting-summarizer", "Meeting Summarizer", "speech · offline",
     "Meeting audio in; transcript, summary and action items out. Runs fully offline, no accounts, no keys.",
     ["Whisper", "Transformers", "PyTorch"], "#f472b6"),
    ("shipped", "Shipped", "AI · Jira recap",
     "Turns Jira ticket history into a Wrapped-style sprint recap that refuses to invent a single number.",
     ["pandas", "Claude API", "Streamlit"], "#fb923c"),
    ("web-scraper-pipeline", "Web Scraper Pipeline", "data · pipeline",
     "Streaming fetch, parse, clean and store, with robots.txt checks and polite rate limiting built in.",
     ["requests", "BeautifulSoup", "SQLite"], "#22d3ee"),
    ("invoice-generator", "Invoice Generator", "automation · pdf",
     "Turns logged billable work into PDF invoices with tax, discounts and late fees, and can email them out.",
     ["Python", "fpdf2", "CSV"], "#818cf8"),
    ("portfolio-site", "Portfolio Site", "static site · CI/CD",
     "Markdown in, static site out, with an optional headless CMS and a GitHub Actions deploy on every push.",
     ["Pelican", "Contentful", "Actions"], "#2dd4bf"),
]

if __name__ == "__main__":
    (OUT / "banner.svg").write_text(banner(), encoding="utf8")
    for slug, label, comment in [
        ("about", "cat about.md", "# who's behind the keyboard"),
        ("projects", "ls ~/projects", "# more on the way"),
        ("stack", "which tools", "# what I reach for"),
        ("stats", "git log --stat", "# the receipts"),
    ]:
        (OUT / f"h-{slug}.svg").write_text(header(slug, label, comment), encoding="utf8")
    for p in PROJECTS:
        (OUT / f"card-{p[0]}.svg").write_text(card(*p), encoding="utf8")
    (OUT / "footer.svg").write_text(footer(), encoding="utf8")
    print("wrote", len(list(OUT.glob("*.svg"))), "svgs")

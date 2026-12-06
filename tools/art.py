#!/usr/bin/env python3
"""Draws the profile README's SVG art into assets/ (needs fontTools). Text becomes outlines, so it looks the same everywhere."""
import math
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets'; OUT.mkdir(exist_ok=True)
FONT = '/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf'
FONTS = {}


def font(weight):
    if weight not in FONTS:
        f = instantiateVariableFont(TTFont(FONT), {'wght': weight, 'wdth': 100})
        FONTS[weight] = (f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return FONTS[weight]


def text(s, x, y, size, weight=700, gap=0.0, anchor='l'):
    glyphs, cmap, upm = font(weight)
    k = size / upm
    w = sum(glyphs[cmap.get(ord(c), '.notdef')].width * k + gap for c in s) - gap
    x -= {'l': 0, 'm': w / 2, 'r': w}[anchor]
    d = []
    for c in s:
        g = glyphs[cmap.get(ord(c), '.notdef')]
        pen = SVGPathPen(glyphs, ntos=lambda v: ('%.2f' % v).rstrip('0').rstrip('.'))
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        d.append(pen.getCommands())
        x += g.width * k + gap
    return ''.join(d), w


GRAD = ('<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#19d3c5"/><stop offset=".5" stop-color="#3f86f2"/>'
        '<stop offset="1" stop-color="#a35cf0"/></linearGradient>')
BG = ('<linearGradient id="bg" x1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1730"/><stop offset=".6" stop-color="#121a3d"/>'
      '<stop offset="1" stop-color="#1f1640"/></linearGradient>')


def save(name, w, h, body, defs=''):
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
                            f'<defs>{GRAD}{BG}{defs}</defs>{body}</svg>\n')


def wave(x0, x1, y, amp, period, phase):
    return 'M' + 'L'.join(f'{x:.1f} {y + amp * math.sin((x - x0) / period * 2 * math.pi + phase):.2f}' for x in range(int(x0), int(x1) + 1, 8))


def scallop(cx, cy, r, lobes=9):
    pts = []
    for i in range(180):
        a = math.radians(i * 2); q = r * (1 + .055 * math.cos(lobes * a))
        pts.append(f'{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}')
    return 'M' + 'L'.join(pts) + 'Z'


def gear(cx, cy, r, teeth=12, depth=.16):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        q = r * (1 + depth) if i % 4 in (1, 2) else r
        pts.append(f'{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}')
    return 'M' + 'L'.join(pts) + 'Z'


def icon(kind):                        # drawn in a 24x24 box
    s = 'fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
    return {
        'gear': f'<path {s} d="{gear(12, 12, 7.2, 8, .22)}"/><circle {s} cx="12" cy="12" r="2.6"/>',
        'brain': f'<circle {s} cx="6" cy="7" r="2"/><circle {s} cx="6" cy="17" r="2"/><circle {s} cx="18" cy="12" r="2"/><circle {s} cx="12" cy="4" r="1.6"/><circle {s} cx="12" cy="20" r="1.6"/><path {s} d="M8 7.5l8 3.8M8 16.5l8-3.8M7.400 5.600 10.600 4.600M7.400 18.400l3.200 1"/>',
        'chart': f'<path {s} d="M3 20h18"/><path {s} d="M6 16V11M10 16V7M14 16v-6M18 16V5"/><path {s} d="M5 9l4-4 4 3 6-5"/>',
        'chip': f'<rect {s} x="6" y="6" width="12" height="12" rx="2"/><path {s} d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/>',
        'terminal': f'<rect {s} x="3" y="4" width="18" height="16" rx="2.500"/><path {s} d="M7 9l3 3-3 3M12.500 15H17"/>',
        'desktop': f'<rect {s} x="3" y="4" width="18" height="12" rx="2.200"/><path {s} d="M9 20h6M12 16v4"/>',
        'sensor': f'<path {s} d="M5 13a7 7 0 0 1 14 0M8 13a4 4 0 0 1 8 0"/><circle cx="12" cy="13" r="1.400" fill="currentColor"/><path {s} d="M12 15v5"/>',
        'cloud': f'<path {s} d="M7 18a4.500 4.500 0 0 1-.6-9 6 6 0 0 1 11.400 1.600A3.800 3.800 0 0 1 17.500 18z"/>',
        'bolt': f'<path {s} d="M13 2L5 13.500h6L10 22l9-12h-6z"/>',
        'mail': f'<rect {s} x="3" y="5" width="18" height="14" rx="2.200"/><path {s} d="M4 7l8 6 8-6"/>',
        'chat': f'<path {s} d="M4 19.500l1.300-4A8 8 0 1 1 8.500 18.700z"/>',
        'cart': f'<path {s} d="M3 4h2.500l2.200 11h10.300l2-7.500H6.300"/><circle cx="9" cy="19" r="1.400" fill="currentColor"/><circle cx="17" cy="19" r="1.400" fill="currentColor"/>',
    }[kind]


def header(name, title):
    W, H = 1000, 70
    d, w = text(title, 4, 36, 30, 750, 0.4)
    fr = ';'.join(wave(0, W, 55, 4, 90, -p * math.pi / 4) for p in range(9))
    save(f'h-{name}.svg', W, H,
         f'<path d="{d}" fill="url(#g)"/>'
         f'<path d="{wave(0, W, 55, 4, 90, 0)}" fill="none" stroke="url(#g)" stroke-width="2.5" stroke-linecap="round" mask="url(#m)">'
         f'<animate attributeName="d" values="{fr}" dur="4s" repeatCount="indefinite"/></path>',
         '<linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".55"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="m"><rect width="1000" height="70" fill="url(#f)"/></mask>')


def badge(name, kind, back, front):
    save(f'i-{name}.svg', 64, 64, f'<path d="{scallop(32, 32, 28)}" fill="{back}"><animateTransform attributeName="transform" type="rotate" '
         f'from="0 32 32" to="40 32 32" dur="6s" repeatCount="indefinite"/></path><g transform="translate(17 17) scale(1.25)" color="{front}">{icon(kind)}</g>')


def pill(name, label, kind=None, filled=False):
    pad, size = 20, 15
    lead = 26 if kind else 0
    d, w = text(label, pad + lead, 27, size, 700 if filled else 600, 0.3)
    W = round(w + 2 * pad + lead)
    back = 'url(#g)' if filled else '#132342'
    ic = f'<g transform="translate({pad - 3} 10.5) scale(.82)" color="#fff">{icon(kind)}</g>' if kind else ''
    save(f'{name}.svg', W, 42, f'<rect x="1" y="1" width="{W - 2}" height="40" rx="20" fill="{back}" stroke="#6fa8f0" stroke-opacity=".7"/>{ic}<path d="{d}" fill="#fff"/>')


def banner():
    W, H = 1200, 320
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="28" fill="url(#bg)" stroke="#6f8fd8" stroke-opacity=".45"/>',
         f'<path d="{wave(30, W - 30, 250, 12, 360, 0)}" fill="none" stroke="#3f86f2" stroke-opacity=".16" stroke-width="2"/>',
         f'<path d="{wave(30, W - 30, 280, 10, 460, 1.7)}" fill="none" stroke="#a35cf0" stroke-opacity=".14" stroke-width="2"/>']
    d, w = text('Hemang Joshi', 70, 135, 72, 780, 0.3)
    b.append(f'<path d="{d}" fill="url(#g)"/>')
    d, _ = text('Founder, hjLabs.in', 72, 180, 24, 600, 0.3)
    b.append(f'<path d="{d}" fill="#dfe8ff"/>')
    # what I build: one line at a time, sliding up
    lines = ['Industrial automation machines', 'AI agents and machine learning', 'Algorithmic trading systems',
             'IoT devices and dashboards', 'Developer tools and Linux desktops']
    n, dur = len(lines), 2.6 * len(lines)
    for i, s in enumerate(lines):
        d, _ = text(s, 72, 228, 22, 500, 0.2)
        t0, t1 = i / n, (i + 1) / n
        e = .045
        kt = sorted({0, max(0, t0 - .0001), t0, min(1, t0 + e), max(0, t1 - e), t1, 1})
        def at(t):
            if t < t0 or t > t1: return 0, 14
            if t < t0 + e: return (t - t0) / e, 14 * (1 - (t - t0) / e)
            if t > t1 - e: return (t1 - t) / e, -14 * (1 - (t1 - t) / e)
            return 1, 0
        ops = ';'.join(f'{at(t)[0]:.2f}' for t in kt); ys = ';'.join(f'0 {at(t)[1]:.1f}' for t in kt); kts = ';'.join(f'{t:.4f}' for t in kt)
        b.append(f'<g opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" values="{ops}" keyTimes="{kts}" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="{ys}" keyTimes="{kts}" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<path d="{d}" fill="#9fd8ff"/></g>')
    b.append('<rect x="72" y="244" width="46" height="4" rx="2" fill="url(#g)"><animate attributeName="width" values="46;120;46" dur="2.6s" repeatCount="indefinite"/></rect>')
    # right: two gears turning, wired into a small neural network
    gx, gy = 840, 160
    b.append(f'<g><path d="{gear(gx, gy, 54, 14, .17)}" fill="#18305c" stroke="#3f86f2" stroke-width="2"/><circle cx="{gx}" cy="{gy}" r="18" fill="#0b1730" stroke="#3f86f2" stroke-width="2"/>'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {gx} {gy}" to="360 {gx} {gy}" dur="14s" repeatCount="indefinite"/></g>')
    hx, hy = gx - 74, gy + 72
    b.append(f'<g><path d="{gear(hx, hy, 30, 8, .22)}" fill="#22305e" stroke="#19d3c5" stroke-width="2"/><circle cx="{hx}" cy="{hy}" r="9" fill="#0b1730" stroke="#19d3c5" stroke-width="2"/>'
             f'<animateTransform attributeName="transform" type="rotate" from="22 {hx} {hy}" to="-338 {hx} {hy}" dur="8s" repeatCount="indefinite"/></g>')
    layers = [[(990, 80), (990, 160), (990, 240)], [(1080, 115), (1080, 205)], [(1140, 160)]]
    src = (gx + 62, gy)
    edges = [(src, p) for p in layers[0]] + [(a, c) for a in layers[0] for c in layers[1]] + [(a, layers[2][0]) for a in layers[1]]
    for i, ((x1, y1), (x2, y2)) in enumerate(edges):
        p = f'M{x1} {y1}C{(x1 + x2) / 2} {y1} {(x1 + x2) / 2} {y2} {x2} {y2}'
        b.append(f'<path d="{p}" fill="none" stroke="#6f8fd8" stroke-opacity=".35" stroke-width="1.6"/>')
        b.append(f'<circle r="3" fill="#9fd8ff"><animateMotion path="{p}" dur="2.4s" begin="{(i * .23) % 2.4:.2f}s" repeatCount="indefinite"/></circle>')
    for li, layer in enumerate(layers):
        for j, (x, y) in enumerate(layer):
            c = ['#19d3c5', '#3f86f2', '#a35cf0'][li]
            b.append(f'<circle cx="{x}" cy="{y}" r="11" fill="#0b1730" stroke="{c}" stroke-width="2.4"/>'
                     f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"><animate attributeName="r" values="3;6;3" dur="2.4s" begin="{(li * .5 + j * .3):.1f}s" repeatCount="indefinite"/></circle>')
    save('banner.svg', W, H, ''.join(b))


def pipeline():
    W, H = 1200, 230
    steps = [('gear', 'MACHINES'), ('sensor', 'SENSORS'), ('cloud', 'CLOUD'), ('brain', 'AI MODELS'), ('bolt', 'DECISIONS')]
    xs = [130 + i * 235 for i in range(5)]
    ys = [100 + (14 if i % 2 else -14) for i in range(5)]
    p = f'M{xs[0]} {ys[0]}' + ''.join(f'C{xs[i] + 110} {ys[i]} {xs[i + 1] - 110} {ys[i + 1]} {xs[i + 1]} {ys[i + 1]}' for i in range(4))
    cols = [('#14365c', '#cfeaff'), ('#16404c', '#c9fff7'), ('#1f2f66', '#dbe3ff'), ('#33275f', '#eadcff'), ('#14365c', '#cfeaff')]
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="28" fill="url(#bg)" stroke="#6f8fd8" stroke-opacity=".45"/>',
         f'<path d="{wave(30, W - 30, 60, 12, 320, 0)}" fill="none" stroke="#3f86f2" stroke-opacity=".14" stroke-width="2"/>',
         f'<path d="{p}" fill="none" stroke="#6f8fd8" stroke-opacity=".3" stroke-width="3"/>',
         f'<path d="{p}" fill="none" stroke="url(#g)" stroke-width="4" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">'
         f'<animate attributeName="stroke-dashoffset" values="100;0;0" keyTimes="0;.8;1" dur="7s" calcMode="spline" keySplines=".35 0 .25 1;0 0 1 1" repeatCount="indefinite"/></path>']
    for i, ((kind, label), (back, front)) in enumerate(zip(steps, cols)):
        x, y = xs[i], ys[i]
        t0 = max(.02, .8 * i / 4 - .05)
        b.append(f'<path d="{scallop(x, y, 40)}" fill="{back}"><animateTransform attributeName="transform" type="rotate" from="0 {x} {y}" '
                 f'to="{40 if i % 2 else -40} {x} {y}" dur="6s" repeatCount="indefinite"/></path>')
        b.append(f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="#fff" stroke-opacity="0" stroke-width="2"><animate attributeName="stroke-opacity" '
                 f'values="0;0;.75;0;0" keyTimes="0;{t0:.3f};{t0 + .05:.3f};{min(.97, t0 + .17):.3f};1" dur="7s" repeatCount="indefinite"/>'
                 f'<animate attributeName="r" values="40;40;44;60;60" keyTimes="0;{t0:.3f};{t0 + .05:.3f};{min(.97, t0 + .17):.3f};1" dur="7s" repeatCount="indefinite"/></circle>')
        b.append(f'<g transform="translate({x - 18} {y - 18}) scale(1.5)" color="{front}">{icon(kind)}</g>')
        d, _ = text(label, x, 188, 15, 650, 1.6, 'm')
        b.append(f'<path d="{d}" fill="#dfe8ff"/>')
    b.append(f'<circle r="7" fill="#fff"><animateMotion path="{p}" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="spline" keySplines=".35 0 .25 1;0 0 1 1" dur="7s" repeatCount="indefinite"/></circle>')
    save('pipeline.svg', W, H, ''.join(b))


banner()
pipeline()
for n, t in (('about', 'About'), ('build', 'What I build'), ('flow', 'From the factory floor to a decision'), ('new', 'New and active'),
             ('featured', 'Most starred'), ('stack', 'Tech stack'), ('stats', 'Stats'), ('certs', 'Certifications'), ('work', 'Work with me')):
    header(n, t)
A, B = ('#14365c', '#cfeaff'), ('#33275f', '#eadcff')
for i, k in enumerate(('gear', 'brain', 'chart', 'chip', 'terminal', 'desktop')):
    badge(k, k, *(A if i % 2 == 0 else B))
pill('b-machines', 'Custom machines', 'gear')
pill('b-ai', 'AI/ML consulting', 'brain')
pill('b-store', 'Store', 'cart')
pill('b-mail', 'Email', 'mail')
pill('b-chat', 'WhatsApp', 'chat')

#!/usr/bin/env python3
"""Draws the animated SVG art for the profile README.

Run `python3 scripts/make_art.py` from the repo root; it rewrites everything in assets/.
Every animation is CSS or SMIL inside the SVG (no JavaScript), so GitHub renders it in <img>.
"""
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
(OUT / "cards").mkdir(parents=True, exist_ok=True)

SANS = "'Segoe UI','Inter',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,'Noto Sans Bengali','Nirmala UI','Bangla Sangam MN',sans-serif"
MONO = "'JetBrains Mono','Cascadia Code','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
INK, MUTED, DIM = "#e9efff", "#9fb0d6", "#5d6f99"
CYAN, GOLD, MINT, PINK, VIOLET, CORAL = "#7AE7FF", "#F7C35C", "#5CEBB0", "#FF8AD8", "#B49BFF", "#FF7A59"

BASE_CSS = f"""
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
"""


def svg(w, h, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f'<style>{BASE_CSS}{css}</style>{body}</svg>\n')


def t(x, y, s, size, fill=INK, cls="sans", weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def stars(rng, n, w, h, ymax=None, cls="tw"):
    out = []
    for i in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, ymax or h)
        r = rng.choice([0.6, 0.8, 1.0, 1.2, 1.6])
        d = rng.uniform(2.5, 7)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" class="{cls}" '
                   f'style="animation-duration:{d:.1f}s;animation-delay:-{rng.uniform(0, d):.1f}s"/>')
    return "".join(out)


TWINKLE = "@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}} .tw{animation:tw 4s ease-in-out infinite}"


def typed_line(x, y, text, size, color, slot, cycle, start_offset, char_w, caret=True, uid="l"):
    """A line that types in, holds, and erases inside one slot of a repeating cycle (SMIL)."""
    w = len(text) * char_w + 4
    t0, t1 = start_offset / cycle, (start_offset + 1.3) / cycle
    t2, t3 = (start_offset + slot - 0.6) / cycle, (start_offset + slot - 0.2) / cycle
    if t0 == 0:
        kt, vals = f"0;{t1:.4f};{t2:.4f};{t3:.4f};1", f"0;{w:.0f};{w:.0f};0;0"
        kx = f"{x};{x + w:.0f};{x + w:.0f};{x};{x}"
    else:
        kt, vals = f"0;{t0:.4f};{t1:.4f};{t2:.4f};{t3:.4f};1", f"0;0;{w:.0f};{w:.0f};0;0"
        kx = f"{x};{x};{x + w:.0f};{x + w:.0f};{x};{x}"
    vis = f"0;{t0:.4f};{t3:.4f};1" if t0 else f"0;{t3:.4f};1"
    vis_v = "0;1;0;0" if t0 else "1;0;0"
    cid = f"clip-{uid}"
    s = (f'<clipPath id="{cid}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="0">'
         f'<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" keyTimes="{kt}" values="{vals}"/>'
         f'</rect></clipPath>'
         f'<g clip-path="url(#{cid})">{t(x, y, text, size, color, "mono", 500)}</g>')
    if caret:
        s += (f'<rect y="{y - size * 0.85}" width="{size * 0.55:.1f}" height="{size * 1.05:.1f}" fill="{CYAN}" opacity="0">'
              f'<animate attributeName="x" dur="{cycle}s" repeatCount="indefinite" keyTimes="{kt}" values="{kx}"/>'
              f'<animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" '
              f'keyTimes="{vis}" values="{vis_v}"/></rect>')
    return s



# ---------------------------------------------------------------- hand-sketched name
def sketch_name(x, y, text, size, frames=3, fps_cycle=0.42):
    """Cream, hand-hatched letters with a rough outline that 'boils': a few jittered frames shown in turn (CSS only)."""
    rng = random.Random(42)
    defs, css, out = [], [], []
    for f in range(frames):
        lines = []
        xx = 0.0
        while xx < 96:
            w = rng.choice([1.6, 2.2, 2.8, 3.4, 4.2])
            op = rng.uniform(.7, 1)
            wob = rng.uniform(-2.2, 2.2)
            lines.append(f'<path d="M{xx:.1f} -4 L{xx + wob:.1f} 60 L{xx - wob * .6:.1f} 124" stroke="#f3ead2" stroke-width="{w}" stroke-opacity="{op:.2f}" fill="none"/>')
            xx += rng.uniform(3.2, 6.0)
        defs.append(f'<pattern id="hat{f}" width="96" height="120" patternUnits="userSpaceOnUse" patternTransform="translate({f * 31} {f * 17})">'
                    f'<rect width="96" height="120" fill="#6e6b5d"/>{"".join(lines)}</pattern>'
                    + "".join(f'<filter id="r{k}{f}" x="-4%" y="-30%" width="108%" height="160%">'
                              f'<feTurbulence type="fractalNoise" baseFrequency="{fq}" numOctaves="2" seed="{f * 7 + 3 + k}"/>'
                              f'<feColorMatrix type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 0 1" result="n"/>'
                              f'<feDisplacementMap in="SourceGraphic" in2="n" scale="{sc}" xChannelSelector="R" yChannelSelector="G"/></filter>'
                              for k, fq, sc in ((0, .11, 5), (1, .09, 3.2), (2, .07, 1.8))))
        txt = lambda extra: (f'<text x="{x}" y="{y}" class="sans" font-size="{size}" font-weight="900" '
                             f'letter-spacing="1" stroke-linejoin="round" {extra}>{escape(text)}</text>')
        out.append(f'<g class="fr fr{f}" style="animation-delay:-{f * fps_cycle / frames:.2f}s">'
                   + f'<g filter="url(#r0{f})">' + txt('fill="none" stroke="#8d9a92" stroke-width="10" stroke-opacity=".65"') + '</g>'
                   + f'<g filter="url(#r1{f})">' + txt('fill="none" stroke="#0d1411" stroke-width="7"') + '</g>'
                   + f'<g filter="url(#r2{f})">' + txt(f'fill="url(#hat{f})" stroke="#1d2622" stroke-width="1.4"') + '</g>'
                   + '</g>')
    span = 100 / frames
    css.append(f"@keyframes boil{{0%,{span - .01:.2f}%{{opacity:1}}{span:.2f}%,100%{{opacity:0}}}}"
               f".fr{{opacity:0;animation:boil {fps_cycle}s linear infinite}}.fr0{{opacity:1}}")
    return "".join(defs), "".join(out), "".join(css)

# ---------------------------------------------------------------- hero
def hero():
    W, H = 1200, 480
    rng = random.Random(165)
    lines = [
        "Software Engineering student @ DIU, Dhaka",
        "Building AI that checks its own sources",
        "Bangla-first apps for farmers & workers",
        "Space sims on real NASA data & physics",
        "Robots, research papers, real users",
    ]
    slot, cycle = 4.0, 4.0 * len(lines)
    css = TWINKLE + """
@keyframes drift{from{transform:translateX(0)}to{transform:translateX(-50%)}}
.ticker{animation:drift 38s linear infinite}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:.15}} .blink{animation:blink 1.2s steps(1) infinite}
@keyframes scan{0%{transform:translateY(-80px)}100%{transform:translateY(560px)}} .scan{animation:scan 7s linear infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}} .bob{animation:bob 4s ease-in-out infinite}
@keyframes shoot{0%{transform:translate(0,0);opacity:0}4%{opacity:1}12%{transform:translate(380px,150px);opacity:0}100%{opacity:0;transform:translate(380px,150px)}}
.shoot{animation:shoot 9s ease-out infinite}
"""
    b = [f'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#040714"/><stop offset=".55" stop-color="#0a1534"/><stop offset="1" stop-color="#160b30"/></linearGradient>
<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fffbe6"/><stop offset=".35" stop-color="#ffd76e"/><stop offset=".7" stop-color="#ff9a3c"/><stop offset="1" stop-color="#ff5e3a" stop-opacity="0"/></radialGradient>
<radialGradient id="neb1"><stop offset="0" stop-color="#6a4cff" stop-opacity=".35"/><stop offset="1" stop-color="#6a4cff" stop-opacity="0"/></radialGradient>
<radialGradient id="neb2"><stop offset="0" stop-color="#00c2ff" stop-opacity=".22"/><stop offset="1" stop-color="#00c2ff" stop-opacity="0"/></radialGradient>
<radialGradient id="earth" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#9be7ff"/><stop offset=".45" stop-color="#2f7de1"/><stop offset="1" stop-color="#0b2a6b"/></radialGradient>
<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="700" y2="0" spreadMethod="repeat">
 <stop offset="0" stop-color="{CYAN}"/><stop offset=".25" stop-color="{VIOLET}"/><stop offset=".5" stop-color="{PINK}"/><stop offset=".75" stop-color="{GOLD}"/><stop offset="1" stop-color="{CYAN}"/>
 <animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="700 0" dur="7s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="scanG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".07"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#7aa2ff" stroke-opacity=".06"/></pattern>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="26"/></clipPath>
<path id="orbit" d="M 975 362 a 110 34 0 1 0 220 0 a 110 34 0 1 0 -220 0"/>
<path id="sig" d="M 1085 342 Q 1150 230 1112 140"/>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>
<ellipse cx="760" cy="120" rx="340" ry="170" fill="url(#neb1)"><animateTransform attributeName="transform" type="translate" values="0 0;-40 18;0 0" dur="24s" repeatCount="indefinite"/></ellipse>
<ellipse cx="420" cy="420" rx="380" ry="150" fill="url(#neb2)"><animateTransform attributeName="transform" type="translate" values="0 0;50 -12;0 0" dur="30s" repeatCount="indefinite"/></ellipse>
{stars(rng, 120, W, H)}
<line x1="300" y1="40" x2="380" y2="70" stroke="#fff" stroke-width="1.6" stroke-linecap="round" class="shoot"/>
''']
    # sun + corona + solar wind
    b.append('<g>')
    for i in range(3):
        b.append(f'<circle cx="-30" cy="250" r="170" fill="none" stroke="{GOLD}" stroke-width="2" opacity="0">'
                 f'<animate attributeName="r" values="170;360" dur="6s" begin="{i * 2}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".55;0" dur="6s" begin="{i * 2}s" repeatCount="indefinite"/></circle>')
    b.append('<circle cx="-30" cy="250" r="215" fill="url(#sun)"><animate attributeName="r" values="210;222;210" dur="5s" repeatCount="indefinite"/></circle>')
    for i in range(16):
        y = rng.uniform(40, 440)
        d = rng.uniform(5, 11)
        ln = rng.uniform(18, 46)
        b.append(f'<line x1="170" y1="{y:.0f}" x2="{170 + ln:.0f}" y2="{y:.0f}" stroke="{GOLD}" stroke-opacity=".38" stroke-width="1.4" stroke-linecap="round">'
                 f'<animateTransform attributeName="transform" type="translate" from="0 0" to="1100 0" dur="{d:.1f}s" begin="-{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/></line>')
    b.append('</g>')
    # earth, moon, spacecraft, signal
    b.append(f'''<use href="#orbit" fill="none" stroke="#3a5596" stroke-dasharray="3 7" opacity=".7"/>
<circle r="4.5" fill="#cfd6e6"><animateMotion dur="16s" repeatCount="indefinite" rotate="0"><mpath href="#orbit"/></animateMotion></circle>
<circle cx="1085" cy="362" r="34" fill="#2f7de1" opacity=".18" filter="url(#glow)"/>
<circle cx="1085" cy="362" r="24" fill="url(#earth)"/>
<path d="M1067 354 q8 -8 16 -2 q6 6 14 0 M1071 370 q10 4 20 -4" stroke="#5CEBB0" stroke-opacity=".7" stroke-width="3" fill="none" stroke-linecap="round"/>
<use href="#sig" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="2 6"/>
<circle r="5" fill="{CYAN}" filter="url(#glow)"><animateMotion dur="3.6s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.75;1" calcMode="linear"><mpath href="#sig"/></animateMotion>
<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.74;.76;1" dur="3.6s" repeatCount="indefinite"/></circle>
<g class="bob"><g transform="translate(1112 128)">
<rect x="-26" y="-5" width="16" height="10" fill="#3b6bd6" stroke="{CYAN}" stroke-width=".8"/><rect x="10" y="-5" width="16" height="10" fill="#3b6bd6" stroke="{CYAN}" stroke-width=".8"/>
<rect x="-9" y="-8" width="18" height="16" rx="3" fill="#dfe6f5"/><circle cx="0" cy="-12" r="3" fill="none" stroke="#dfe6f5" stroke-width="2"/>
<circle r="16" fill="none" stroke="{MINT}" stroke-width="1.5" opacity="0"><animate attributeName="r" values="10;28" dur="3.6s" begin="2.7s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="3.6s" begin="2.7s" repeatCount="indefinite"/></circle>
</g></g>
{t(985, 230, "ORDER IN FLIGHT", 11, CYAN, "mono", 600, extra='opacity=".75"')}
{t(985, 246, "12 min 41 s to target", 11, MUTED, "mono", 400)}''')
    # text block
    x0 = 268
    sk_defs, sk_body, sk_css = sketch_name(x0 - 2, 198, "Shariar Ahmed", 84)
    b.append(f'<defs>{sk_defs}</defs>')
    b.append(f'''<g>
<circle cx="{x0 + 6}" cy="104" r="5" fill="{MINT}" class="blink"/>
{t(x0 + 20, 109, "MISSION CONTROL ONLINE  ·  DHAKA, BANGLADESH  ·  UTC+06", 13, MUTED, "mono", 600, extra='letter-spacing="1.5"')}
{sk_body}
{t(x0, 254, ">", 22, MINT, "mono", 700)}''')
    for i, ln in enumerate(lines):
        b.append(typed_line(x0 + 24, 254, ln, 22, "#d7e4ff", slot, cycle, i * slot, 13.3, uid=f"h{i}"))
    chips = ["Bangla + English", "Verifiable AI", "Space & science code", "Embedded + vision"]
    cx = x0
    for c in chips:
        w = len(c) * 8.1 + 30
        b.append(f'<rect x="{cx}" y="290" width="{w:.0f}" height="32" rx="16" fill="#ffffff" fill-opacity=".05" stroke="#8fb3ff" stroke-opacity=".35"/>'
                 + t(cx + w / 2, 311, c, 14, "#cdd9f5", "sans", 500, "middle"))
        cx += w + 10
    b.append('</g>')
    # ticker
    tick = "   •   ".join(["JUKTI · LEGAL AI FOR BANGLADESH", "সবুজবিধি · CROP DOCTOR", "SIGNAL DELAY · NASA DATA GAME",
                             "SOLAR SWARM · CME EARLY WARNING", "PROHORI · RIVER-CLEANING ROBOT", "IS 99% REAL? · DATASET AUDIT",
                             "ANCHOR AI · CIVIC TRUST", "MAYA · MATERNAL HEALTH"]) + "   •   "
    b.append(f'''<line x1="0" y1="420" x2="{W}" y2="420" stroke="#8fb3ff" stroke-opacity=".18"/>
<rect y="420" width="{W}" height="60" fill="#000" fill-opacity=".25"/>
<g class="ticker">{t(0, 456, tick + tick, 14, "#8ea6d8", "mono", 500, extra='letter-spacing="1"')}</g>
<rect class="scan" width="{W}" height="80" fill="url(#scanG)"/>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="26" fill="none" stroke="#8fb3ff" stroke-opacity=".22" stroke-width="1.5"/>''')
    return svg(W, H, "".join(b), "Shariar Ahmed — Software Engineering student at DIU building verifiable AI, Bangla-first apps and space simulations", css + sk_css)


# ---------------------------------------------------------------- about: phosphor terminal
def _reveal(uid, x, y, w, size, cyc, start, dur, inner):
    """Clip-reveal `inner` left to right from `start` for `dur` seconds, hold, clear before the loop restarts."""
    k0, k1, k2 = start / cyc, (start + dur) / cyc, (cyc - 0.7) / cyc
    return (f'<clipPath id="{uid}"><rect x="{x - 4}" y="{y - size * 1.1:.0f}" height="{size * 1.6:.0f}" width="0">'
            f'<animate attributeName="width" dur="{cyc}s" repeatCount="indefinite" '
            f'keyTimes="0;{k0:.4f};{k1:.4f};{k2:.4f};1" values="0;0;{w:.0f};{w:.0f};0"/></rect></clipPath>'
            f'<g clip-path="url(#{uid})">{inner}</g>')


def about():
    """The intro, drawn as an old green-phosphor terminal so it reads apart from the colourful project cards."""
    W, H = 1200, 500
    cyc = 20.0
    G, GB, GD = "#7CFFB2", "#d8ffe9", "#2f8a5c"   # phosphor, bright, dim
    rows = [
        ("cmd", "whoami"),
        ("out", "Shariar Ahmed · Software Engineering @ Daffodil International University"),
        ("cmd", "cat focus.txt"),
        ("out", "verifiable LLMs · multi-agent systems · RAG in Bangla + English"),
        ("out", "science code tested against real data · ESP32 robots that see"),
        ("cmd", "cat principles.txt"),
        ("out", "tests over vibes · every number traces back to a source · \"not sure\" is an answer"),
        ("cmd", "./open-to --list"),
        ("out", "internships · research collaboration · open source"),
    ]
    css = ("@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}} .cur{animation:blink 1s steps(1) infinite}"
           "@keyframes roll{0%{transform:translateY(-120px)}100%{transform:translateY(560px)}} .roll{animation:roll 6s linear infinite}"
           "@keyframes flk{0%,100%{opacity:1}47%{opacity:1}48%{opacity:.86}49%{opacity:1}83%{opacity:.93}84%{opacity:1}} .flk{animation:flk 7s infinite}"
           "@keyframes led{0%,100%{opacity:1}50%{opacity:.3}} .led{animation:led 1.4s ease-in-out infinite}")
    b = [f'''<defs>
<radialGradient id="crt" cx="50%" cy="48%" r="75%"><stop offset="0" stop-color="#07170f"/><stop offset=".7" stop-color="#040d08"/><stop offset="1" stop-color="#010402"/></radialGradient>
<radialGradient id="vig" cx="50%" cy="50%" r="70%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{G}" stop-opacity="0"/><stop offset=".5" stop-color="{G}" stop-opacity=".07"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></linearGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" fill-opacity=".28"/></pattern>
<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="fr"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="url(#crt)"/>
<rect width="{W}" height="46" fill="{G}" fill-opacity=".05"/><rect y="45" width="{W}" height="1" fill="{G}" fill-opacity=".25"/>
<circle cx="30" cy="23" r="7" fill="none" stroke="{G}" stroke-opacity=".7" stroke-width="1.6"/><circle cx="54" cy="23" r="7" fill="none" stroke="{G}" stroke-opacity=".45" stroke-width="1.6"/><circle cx="78" cy="23" r="7" fill="none" stroke="{G}" stroke-opacity=".25" stroke-width="1.6"/>
{t(W / 2, 29, "shariar@mission-control: ~", 15, GD, "mono", 600, "middle", 'letter-spacing="1"')}
<circle class="led" cx="{W - 120}" cy="23" r="5" fill="{G}"/>{t(W - 108, 28, "ONLINE", 13, G, "mono", 700, extra='letter-spacing="2"')}
<g class="flk" filter="url(#glow)">''']
    y, tc = 100, 0.4
    for i, (kind, s) in enumerate(rows):
        if kind == "cmd":
            if i:
                y += 12
            dur = max(0.5, len(s) * 0.08)
            b.append(t(36, y, "$", 21, G, "mono", 700))
            b.append(_reveal(f"c{i}", 64, y, len(s) * 13 + 10, 21, cyc, tc, dur, t(64, y, s, 21, GB, "mono", 700)))
            tc += dur + 0.4
        else:
            dur = 0.8
            b.append(_reveal(f"c{i}", 64, y, len(s) * 12.5 + 12, 20, cyc, tc, dur, t(64, y, s, 20, G, "mono", 500, extra='fill-opacity=".9"')))
            tc += dur + 0.15
        y += 36
    y += 12
    kc = tc / cyc
    b.append(f'<g opacity="0"><animate attributeName="opacity" dur="{cyc}s" repeatCount="indefinite" calcMode="discrete" '
             f'keyTimes="0;{kc:.4f};{(cyc - .7) / cyc:.4f}" values="0;1;0"/>{t(36, y, "$", 21, G, "mono", 700)}'
             f'<rect class="cur" x="64" y="{y - 18}" width="12" height="23" fill="{G}"/></g></g>')
    cx, cy, R = 1065, 178, 84
    b.append(f'''<g filter="url(#glow)"><circle cx="{cx}" cy="{cy}" r="{R}" fill="{G}" fill-opacity=".03" stroke="{G}" stroke-opacity=".55" stroke-width="1.5"/>
<circle cx="{cx}" cy="{cy}" r="{R * 2 / 3:.0f}" fill="none" stroke="{G}" stroke-opacity=".25"/><circle cx="{cx}" cy="{cy}" r="{R / 3:.0f}" fill="none" stroke="{G}" stroke-opacity=".25"/>
<path d="M{cx - R} {cy}H{cx + R}M{cx} {cy - R}V{cy + R}" stroke="{G}" stroke-opacity=".2"/>
<g><path d="M{cx} {cy}L{cx + R} {cy}A{R} {R} 0 0 0 {cx + R * math.cos(math.radians(40)):.1f} {cy - R * math.sin(math.radians(40)):.1f}Z" fill="{G}" fill-opacity=".22"/>
<path d="M{cx} {cy}L{cx + R} {cy}" stroke="{G}" stroke-width="2"/>
<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="4s" repeatCount="indefinite"/></g>''')
    for i, (dx, dy) in enumerate([(30, -42), (-48, 20), (52, 36), (-18, -60)]):
        b.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="4" fill="{GB}" opacity="0"><animate attributeName="opacity" dur="4s" begin="{i * 0.9 + 0.3:.1f}s" '
                 f'repeatCount="indefinite" values="1;0.1;0" keyTimes="0;0.6;1"/></circle>')
    b.append(f'''</g>{t(cx, cy + R + 28, "SCANNING FOR NEW PROBLEMS", 12, GD, "mono", 700, "middle", 'letter-spacing="2"')}
<rect width="{W}" height="{H}" fill="url(#scan)"/>
<rect class="roll" width="{W}" height="110" fill="url(#band)"/>
<rect width="{W}" height="{H}" fill="url(#vig)"/></g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="none" stroke="{G}" stroke-opacity=".35" stroke-width="1.5"/>''')
    return svg(W, H, "".join(b), "About Shariar: Software Engineering student at DIU focused on verifiable LLMs, multi-agent systems, RAG in Bangla and English, science code and ESP32 robots; open to internships, research collaboration and open source", css)



# ---------------------------------------------------------------- project cards
CW, CH = 600, 340


def motif_jukti(a):
    return f'''<g transform="translate(470 175)">
<circle r="96" fill="{a}" opacity=".06"/><circle r="96" fill="none" stroke="{a}" stroke-opacity=".25" stroke-dasharray="2 6">
<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="40s" repeatCount="indefinite"/></circle>
<path d="M-30 80 h60 M0 80 V-62" stroke="{a}" stroke-width="5" stroke-linecap="round"/><circle cy="-66" r="7" fill="{a}"/>
<g><animateTransform attributeName="transform" type="rotate" values="-7 0 -56;7 0 -56;-7 0 -56" dur="5s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
<path d="M-78 -56 H78" stroke="{a}" stroke-width="5" stroke-linecap="round"/></g>
<g><animateTransform attributeName="transform" type="translate" values="0 9.6;0 -9.6;0 9.6" dur="5s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
<path d="M-78 -56 L-102 0 M-78 -56 L-54 0" stroke="{a}" stroke-opacity=".7" stroke-width="1.6"/><path d="M-108 0 h60 a30 22 0 0 1 -60 0z" fill="{a}" fill-opacity=".85"/>
{t(-78, 40, "চুক্তি", 15, "#fff", "sans", 600, "middle")}</g>
<g><animateTransform attributeName="transform" type="translate" values="0 -9.6;0 9.6;0 -9.6" dur="5s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
<path d="M78 -56 L54 0 M78 -56 L102 0" stroke="{a}" stroke-opacity=".7" stroke-width="1.6"/><path d="M48 0 h60 a30 22 0 0 1 -60 0z" fill="{a}" fill-opacity=".85"/>
{t(78, 40, "আইন", 15, "#fff", "sans", 600, "middle")}</g>
<g transform="translate(64 -98)"><circle r="15" fill="#5CEBB0"><animate attributeName="r" values="13;16;13" dur="2s" repeatCount="indefinite"/></circle>
<path d="M-6 0 l4 5 l9 -10" stroke="#06231a" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
</g>'''


def motif_sobuj(a):
    leaf = "M0 -100 C 62 -70 78 10 0 100 C -78 10 -62 -70 0 -100 Z"
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#7a4a12" opacity=".85"><animate attributeName="r" values="{r};{r + 3};{r}" dur="{d}s" repeatCount="indefinite"/></circle>'
                    for x, y, r, d in [(-18, -20, 8, 2.4), (20, 18, 6, 3.1), (-8, 44, 5, 2.7)])
    return f'''<g transform="translate(470 172)">
<defs><linearGradient id="lf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7CF0A6"/><stop offset="1" stop-color="#15924d"/></linearGradient>
<clipPath id="leafc"><path d="{leaf}"/></clipPath>
<linearGradient id="sc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eaffd9" stop-opacity="0"/><stop offset=".5" stop-color="#eaffd9" stop-opacity=".9"/><stop offset="1" stop-color="#eaffd9" stop-opacity="0"/></linearGradient></defs>
<circle r="118" fill="none" stroke="{a}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="6 10"><animateTransform attributeName="transform" type="rotate" from="0" to="-360" dur="30s" repeatCount="indefinite"/></circle>
<g transform="rotate(18)"><path d="{leaf}" fill="url(#lf)"/>
<path d="M0 -92 V92 M0 -40 L28 -62 M0 -10 L34 -30 M0 22 L30 4 M0 -40 L-28 -62 M0 -10 L-34 -30 M0 22 L-30 4" stroke="#0b5a2e" stroke-opacity=".55" stroke-width="2" fill="none"/>
{spots}
<g clip-path="url(#leafc)"><rect x="-90" y="-14" width="180" height="28" fill="url(#sc)"><animateTransform attributeName="transform" type="translate" values="0 -110;0 110;0 -110" dur="4s" repeatCount="indefinite"/></rect></g></g>
<rect x="-86" y="112" width="172" height="26" rx="13" fill="#04130b" stroke="{a}" stroke-opacity=".6"/>
{t(0, 130, "sure? 64% · ask an officer", 12, a, "mono", 600, "middle")}
</g>'''


def motif_signal(a):
    return f'''<g transform="translate(470 175)">
<path id="sdp" d="M-96 54 Q -10 -120 92 -40" fill="none"/>
<use href="#sdp" stroke="{a}" stroke-opacity=".35" stroke-dasharray="3 6" fill="none"/>
<circle cx="-96" cy="54" r="26" fill="#2f7de1"/><path d="M-112 48 q8 -8 16 -2 q6 6 14 0" stroke="#5CEBB0" stroke-width="3" fill="none" stroke-linecap="round"/>
<circle cx="92" cy="-40" r="20" fill="#c1440e"/><circle cx="86" cy="-46" r="5" fill="#8f2f08"/><circle cx="98" cy="-30" r="3.5" fill="#8f2f08"/>
<circle cx="92" cy="-40" r="20" fill="none" stroke="{a}" stroke-width="2" opacity="0"><animate attributeName="r" values="20;40" dur="4s" begin="3.2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="4s" begin="3.2s" repeatCount="indefinite"/></circle>
<circle r="6" fill="#fff"><animateMotion dur="4s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear"><mpath href="#sdp"/></animateMotion></circle>
<circle r="14" fill="{a}" opacity=".35"><animateMotion dur="4s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear"><mpath href="#sdp"/></animateMotion></circle>
<rect x="-40" y="96" width="156" height="30" rx="6" fill="#070b18" stroke="{a}" stroke-opacity=".5"/>
{t(38, 116, "Δt = 12 min 41 s", 14, a, "mono", 700, "middle")}
{t(-96, 100, "EARTH", 10, MUTED, "mono", 600, "middle")}
{t(92, -72, "MARS", 10, MUTED, "mono", 600, "middle")}
</g>'''


def motif_swarm(a):
    craft = [("S5", 400, 118), ("S1", 458, 150), ("S2", 516, 138), ("S3", 476, 214), ("S4", 530, 196)]
    x_start, x_end, dur = 380, 650, 4.0
    sp = (x_end - x_start) / (dur * 0.8)
    out = [f'''<g>
<defs><linearGradient id="shock" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset=".8" stop-color="{a}" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity=".95"/></linearGradient></defs>
<path d="M458 150 L516 138 L530 196 L476 214 Z M458 150 L530 196 M516 138 L476 214" stroke="{a}" stroke-opacity=".35" fill="none"/>
<g><animateTransform attributeName="transform" type="translate" values="{x_start} 0;{x_end} 0;{x_end} 0" keyTimes="0;.8;1" dur="{dur}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.08;.7;.8;1" dur="{dur}s" repeatCount="indefinite"/>
<path d="M-60 40 Q 6 170 -60 300 L 0 300 Q 40 170 0 40 Z" fill="url(#shock)"/></g>''']
    for name, x, y in craft:
        hit = max(0.01, (x - x_start) / sp / dur)
        h2 = min(0.99, hit + 0.06)
        out.append(f'<g transform="translate({x} {y})"><circle r="16" fill="{a}" opacity="0"><animate attributeName="opacity" values="0;0;.6;0;0" keyTimes="0;{hit:.3f};{hit + .01:.3f};{h2:.3f};1" dur="{dur}s" repeatCount="indefinite"/></circle>'
                   f'<rect x="-7" y="-4" width="14" height="8" rx="2" fill="#e9efff"/><rect x="-17" y="-2.5" width="8" height="5" fill="#3b6bd6"/><rect x="9" y="-2.5" width="8" height="5" fill="#3b6bd6"/>'
                   f'{t(0, 22, name, 10, MUTED, "mono", 700, "middle")}</g>')
    out.append(f'{t(470, 288, "shock sampled before Earth", 12, a, "mono", 600, "middle")}</g>')
    return "".join(out)


def motif_anchor(a):
    rings = "".join(f'<circle r="40" fill="none" stroke="{a}" stroke-width="1.6" opacity="0"><animate attributeName="r" values="40;120" dur="4.5s" begin="{i * 1.5}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values=".7;0" dur="4.5s" begin="{i * 1.5}s" repeatCount="indefinite"/></circle>' for i in range(3))
    return f'''<g transform="translate(470 170)">
<defs><linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset="1" stop-color="{a}" stop-opacity=".45"/></linearGradient></defs>
{rings}
<circle r="110" fill="none" stroke="{a}" stroke-opacity=".18"/><circle r="70" fill="none" stroke="{a}" stroke-opacity=".14"/>
<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="6s" repeatCount="indefinite"/><path d="M0 0 L110 0 A110 110 0 0 0 95 -55 Z" fill="url(#sweep)"/></g>
<g stroke="#e9f3ff" stroke-width="7" fill="none" stroke-linecap="round"><circle cy="-52" r="11"/><path d="M0 -41 V58 M-26 -20 H26 M-50 22 Q -44 58 0 62 Q 44 58 50 22"/></g>
<path d="M-58 26 L-50 14 L-40 28 Z M58 26 L50 14 L40 28 Z" fill="#e9f3ff"/>
<circle cx="66" cy="-58" r="5" fill="#ff5d73"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>
<circle cx="-74" cy="44" r="4" fill="{MINT}"><animate attributeName="opacity" values=".2;1;.2" dur="1.8s" repeatCount="indefinite"/></circle>
</g>'''


def motif_maya(a):
    heart = "M0 34 C -60 -6 -54 -62 -18 -62 C -6 -62 0 -52 0 -46 C 0 -52 6 -62 18 -62 C 54 -62 60 -6 0 34 Z"
    return f'''<g transform="translate(470 168)">
<g><animateTransform attributeName="transform" type="scale" values="1;1.08;1;1.05;1" keyTimes="0;.1;.2;.3;1" dur="1.6s" repeatCount="indefinite"/>
<path d="{heart}" transform="scale(1.55)" fill="{a}" fill-opacity=".22" stroke="{a}" stroke-width="2.2"/></g>
<path d="M-130 4 H-52 L-40 -26 L-26 40 L-12 -58 L4 28 L14 4 H130" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="420" stroke-dashoffset="420">
<animate attributeName="stroke-dashoffset" values="420;0;0;-420" keyTimes="0;.45;.6;1" dur="2.8s" repeatCount="indefinite"/></path>
<rect x="-66" y="88" width="132" height="28" rx="14" fill="#1b0a16" stroke="{a}" stroke-opacity=".6"/>
{t(0, 107, "mother + baby", 12, a, "mono", 600, "middle")}
</g>'''


def motif_saews(a):
    pts = [(-110, 40), (-70, 22), (-30, 30), (10, -4), (50, 10), (90, -46)]
    poly = " ".join(f"{x},{y}" for x, y in pts)
    bars = "".join(f'<rect x="{x - 9}" y="70" width="18" height="0" rx="3" fill="{a}" fill-opacity=".35"><animate attributeName="height" values="0;{h};{h}" keyTimes="0;.3;1" dur="5s" begin="{i * .15}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="y" values="70;{70 - h};{70 - h}" keyTimes="0;.3;1" dur="5s" begin="{i * .15}s" repeatCount="indefinite"/></rect>'
                   for i, ((x, _), h) in enumerate(zip(pts, [30, 44, 38, 62, 54, 90])))
    return f'''<g transform="translate(470 160)">
<path d="M-130 70 H130 M-130 70 V-80" stroke="{MUTED}" stroke-opacity=".5"/>
{bars}
<polyline points="{poly}" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round" stroke-dasharray="320" stroke-dashoffset="320">
<animate attributeName="stroke-dashoffset" values="320;0;0" keyTimes="0;.4;1" dur="5s" repeatCount="indefinite"/></polyline>
<g transform="translate(90 -46)"><circle r="7" fill="{GOLD}"/><circle r="7" fill="none" stroke="{GOLD}" stroke-width="2"><animate attributeName="r" values="7;22" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>
<path d="M0 -10 V-44" stroke="{GOLD}" stroke-width="2"/><path d="M0 -44 h34 l-8 8 l8 8 h-34z" fill="{GOLD}"/></g>
<rect x="-104" y="100" width="208" height="28" rx="14" fill="#041516" stroke="{a}" stroke-opacity=".6"/>
{t(0, 119, "check in early, kindly", 12, a, "mono", 600, "middle")}
</g>'''


def motif_bee(a):
    cells, r = [], 24
    for row in range(4):
        for col in range(4):
            x = col * r * 1.75 + (row % 2) * r * 0.875 - 70
            y = row * r * 1.5 - 56
            pts = " ".join(f"{x + r * .92 * math.cos(math.radians(60 * k + 30)):.1f},{y + r * .92 * math.sin(math.radians(60 * k + 30)):.1f}" for k in range(6))
            bad = (row, col) in [(1, 2), (2, 0)]
            dup = (row, col) in [(0, 1), (3, 2)]
            fill = "#ff5d73" if bad else (VIOLET if dup else a)
            op = ".75" if bad or dup else ".18"
            anim = (f'<animate attributeName="fill-opacity" values=".2;.85;.2" dur="2.2s" begin="{(row + col) * .3:.1f}s" repeatCount="indefinite"/>' if bad or dup else "")
            cells.append(f'<polygon points="{pts}" fill="{fill}" fill-opacity="{op}" stroke="{a}" stroke-opacity=".55">{anim}</polygon>')
    return f'''<g transform="translate(470 170)">
{''.join(cells)}
<g><animateMotion dur="7s" repeatCount="indefinite" path="M-40 -30 C 40 -80 90 10 30 40 C -20 70 -90 20 -40 -30 Z"/>
<circle r="30" fill="#fff" fill-opacity=".08" stroke="#fff" stroke-width="4"/><path d="M21 21 L42 42" stroke="#fff" stroke-width="7" stroke-linecap="round"/></g>
<rect x="-112" y="104" width="224" height="28" rx="14" fill="#1a1204" stroke="{a}" stroke-opacity=".6"/>
{t(0, 123, "34.4% augmented copies", 12, a, "mono", 600, "middle")}
</g>'''


def card(slug, chip, title, sub, desc, tags, accent, tint, motif, label):
    css = "@keyframes sheen{0%{transform:translateX(-700px)}60%,100%{transform:translateX(700px)}} .sheen{animation:sheen 6s ease-in-out infinite}" \
          "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}} .pulse{animation:pulse 1.6s ease-in-out infinite}"
    b = [f'''<defs><linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1022"/><stop offset="1" stop-color="{tint}"/></linearGradient>
<radialGradient id="cglow" cx="1" cy="0" r="1"><stop offset="0" stop-color="{accent}" stop-opacity=".28"/><stop offset=".6" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="cf"><rect width="{CW}" height="{CH}" rx="22"/></clipPath></defs>
<g clip-path="url(#cf)"><rect width="{CW}" height="{CH}" fill="url(#cbg)"/><rect width="{CW}" height="{CH}" fill="url(#cglow)"/>
{motif(accent)}
<rect class="sheen" x="0" y="0" width="260" height="{CH}" fill="url(#sh)" transform="skewX(-18)"/>''']
    cw = len(chip) * 7.6 + 34
    b.append(f'<rect x="28" y="28" width="{cw:.0f}" height="26" rx="13" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".55"/>'
             f'<circle cx="42" cy="41" r="4" fill="{accent}" class="pulse"/>{t(52, 46, chip, 12, accent, "mono", 700)}')
    b.append(t(28, 104, title, 38, "#ffffff", "sans", 800, extra='letter-spacing="-.5"'))
    b.append(t(28, 132, sub, 16, accent, "sans", 600))
    for i, ln in enumerate(desc):
        b.append(t(28, 168 + i * 22, ln, 15, "#c4d0ee", "sans", 400))
    tx, ty = 28, CH - 40
    for tg in tags:
        w = len(tg) * 7.2 + 20
        if tx + w > 360:
            break
        b.append(f'<rect x="{tx}" y="{ty}" width="{w:.0f}" height="24" rx="6" fill="#ffffff" fill-opacity=".06" stroke="#ffffff" stroke-opacity=".12"/>'
                 + t(tx + w / 2, ty + 16, tg, 12, "#dbe4fb", "mono", 500, "middle"))
        tx += w + 7
    b.append(f'</g><rect x=".75" y=".75" width="{CW - 1.5}" height="{CH - 1.5}" rx="22" fill="none" stroke="{accent}" stroke-opacity=".35" stroke-width="1.5"/>')
    (OUT / "cards" / f"{slug}.svg").write_text(svg(CW, CH, "".join(b), label, css), encoding="utf-8")


CARDS = [
    ("jukti", "LIVE DEMO", "Jukti", "যুক্তি · legal risk engine for Bangladesh",
     ["Reads a raw contract (PDF, DOCX or a phone", "photo, Bangla or English), finds the risks", "people miss, and checks every legal claim", "against official statute text."],
     ["Python", "FastAPI", "Next.js", "Multi-agent", "OCR"], GOLD, "#1d1430", motif_jukti,
     "Jukti, a multi-agent legal risk engine for Bangladesh that checks every claim against statute text"),
    ("sobujbidhi", "LIVE APP", "সবুজবিধি", "Sobujbidhi · the honest field doctor",
     ["Bengali, mobile-first advisor for potato late", "blight and rice blast: weather risk, a leaf", "photo check that admits when it is unsure,", "and a season ledger."],
     ["Next.js", "TypeScript", "Vision", "Bangla UI"], "#3DDC84", "#06231a", motif_sobuj,
     "Sobujbidhi, a Bengali crop disease advisor whose photo check admits uncertainty"),
    ("signal-delay", "PLAY IN BROWSER", "Signal Delay", "NASA Space Apps 2026 · mission game",
     ["Design a NASA-style mission, then keep the", "robot alive while every order crawls across", "space at light speed. Real orbital physics,", "live solar storms from NASA DONKI."],
     ["TypeScript", "React 19", "Vite", "Vitest"], CORAL, "#1e0f1c", motif_signal,
     "Signal Delay, a deep-space mission game on real NASA data and light-speed delay"),
    ("solar-swarm", "LIVE DEMO", "Solar Swarm", "CME early warning at Sun–Earth L1",
     ["Five spacecraft near L1 sample a solar storm", "before it reaches Earth. Built on real solar-", "wind data, with live NOAA and NASA feeds", "and 21 passing tests."],
     ["Python", "JavaScript", "Space weather"], GOLD, "#221706", motif_swarm,
     "Solar Swarm, five spacecraft near L1 sampling a solar storm before it reaches Earth"),
    ("anchor", "LIVE", "Anchor AI", "Civic trust platform for Bangladesh",
     ["Campus complaints and notices, FIR drafting,", "a verified lawyer directory, GPS safety", "alerts, and a legal assistant on a 7-stage", "RAG pipeline."],
     ["React", "FastAPI", "PostgreSQL", "Redis"], "#4EA8DE", "#071a2c", motif_anchor,
     "Anchor AI, a civic trust platform with campus mode, legal aid and safety alerts"),
    ("maya", "LIVE", "Maya", "Maternal health companion",
     ["A maternal health app for Bangladesh with", "an AI assistant grounded in a medical", "knowledge base, a voice companion and", "MCP tool servers."],
     ["React", "FastAPI", "ChromaDB", "MCP"], "#FF6FA5", "#240a1b", motif_maya,
     "Maya, a maternal health companion with a grounded AI assistant"),
    ("saews", "LIVE DEMO", "SAEWS", "Student early-warning system · capstone",
     ["Spots students who may need support,", "explains why, and suggests kind actions for", "staff to review. Privacy, audit and fairness", "checks built in."],
     ["FastAPI", "Postgres", "scikit-learn"], "#2DD4BF", "#04191b", motif_saews,
     "SAEWS, a student early-warning and decision support system"),
    ("honeybee", "PAPER · ICIP 2027", "Is 99% Real?", "Honey bee disease dataset audit",
     ["A model scores 99.1% on 9,153 web images.", "The audit finds source shortcuts, leaked", "augmented copies and label errors, then", "re-scores it honestly."],
     ["PyTorch", "EfficientNetV2", "Group CV"], "#FFB627", "#1f1503", motif_bee,
     "Is 99% Real? An audit of a honey bee disease image dataset, submitted to ICIP 2027"),
]


# ---------------------------------------------------------------- missions timeline
def missions():
    W, H = 1200, 380
    nodes = [
        ("NASA SPACE APPS 2026", "Regional champion", "Team AiVion · Signal Delay", CORAL),
        ("ICIP 2027", "Paper submitted", "honey bee dataset audit", "#FFB627"),
        ("LEGAL COPILOT", "Final round", "Jukti · legal risk engine", GOLD),
        ("AI BUILDERS CONGRESS", "Final round", "সবুজবিধি · crop doctor", "#3DDC84"),
        ("CAPSTONE", "Shipped", "Solar Swarm · SAEWS", CYAN),
        ("IN THE WORKSHOP", "Building", "Prohori river robot", VIOLET),
    ]
    cyc = 9.0
    css = TWINKLE
    rng = random.Random(7)
    b = [f'''<defs><linearGradient id="mb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#070c1f"/><stop offset="1" stop-color="#120b2a"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<filter id="g2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="mf"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs>
<g clip-path="url(#mf)"><rect width="{W}" height="{H}" fill="url(#mb)"/>{stars(rng, 50, W, H)}
{t(40, 52, "MISSION LOG", 14, MUTED, "mono", 700, extra='letter-spacing="3"')}
{t(W - 40, 52, "2026", 14, MUTED, "mono", 700, "end", 'letter-spacing="3"')}
<line x1="60" y1="200" x2="{W - 60}" y2="200" stroke="#8fb3ff" stroke-opacity=".25" stroke-width="2"/>
<rect x="0" y="198" width="160" height="4" rx="2" fill="url(#beam)"><animateTransform attributeName="transform" type="translate" values="-100 0;{W - 60} 0" dur="{cyc}s" repeatCount="indefinite"/></rect>''']
    n = len(nodes)
    for i, (k, big, small, col) in enumerate(nodes):
        x = 110 + i * (W - 220) / (n - 1)
        up = i % 2 == 0
        hit = ((x + 100) / (W + 40))
        b.append(f'<line x1="{x:.0f}" y1="200" x2="{x:.0f}" y2="{140 if up else 260}" stroke="{col}" stroke-opacity=".45" stroke-dasharray="3 4"/>')
        b.append(f'<circle cx="{x:.0f}" cy="200" r="11" fill="#0a1022" stroke="{col}" stroke-width="3"/>'
                 f'<circle cx="{x:.0f}" cy="200" r="6" fill="{col}" filter="url(#g2)"><animate attributeName="r" values="5;5;10;5;5" keyTimes="0;{hit:.3f};{min(.99, hit + .03):.3f};{min(.995, hit + .09):.3f};1" dur="{cyc}s" repeatCount="indefinite"/></circle>')
        yk, yb, ys = (78, 106, 128) if up else (288, 316, 338)
        b.append(t(x, yk, k, 12, col, "mono", 700, "middle", 'letter-spacing="1.2"'))
        b.append(t(x, yb, big, 21, "#ffffff", "sans", 800, "middle"))
        b.append(t(x, ys, small, 14, "#b9c6e6", "sans", 500, "middle"))
    b.append(f'</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="#8fb3ff" stroke-opacity=".2" stroke-width="1.5"/>')
    return svg(W, H, "".join(b), "Mission log 2026: NASA Space Apps regional champion, ICIP 2027 paper submitted, Jukti and Sobujbidhi in final rounds, capstone projects shipped, Prohori robot in build", css)


# ---------------------------------------------------------------- tech stack
def stack():
    W = 1200
    rows = [
        ("LANGUAGES", CYAN, ["Python", "TypeScript", "JavaScript", "C++ (Arduino)", "SQL"]),
        ("FRONTEND", VIOLET, ["React", "Next.js", "Vite", "Tailwind CSS", "PWA"]),
        ("BACKEND", MINT, ["FastAPI", "Flask", "Node.js", "Express", "Alembic"]),
        ("DATA", GOLD, ["PostgreSQL", "MySQL", "SQLite", "Redis", "Supabase", "ChromaDB"]),
        ("AI / ML", PINK, ["RAG", "Multi-agent LLMs", "PyTorch", "scikit-learn", "ONNX", "EasyOCR"]),
        ("MODELS", "#FF9F6B", ["Claude", "Gemini", "Groq", "OpenRouter", "MCP"]),
        ("SHIP & TEST", "#4EA8DE", ["pytest", "Vitest", "Playwright", "Docker", "GitHub Actions", "Vercel", "Railway"]),
        ("HARDWARE", "#2DD4BF", ["ESP32", "ESP32-CAM", "IMU + GPS", "Load cells"]),
    ]
    H = 70 + len(rows) * 50 + 20
    css = "@keyframes sweep{0%{transform:translateX(-300px)}100%{transform:translateX(1500px)}} .sw{animation:sweep 5s linear infinite}"
    b = [f'''<defs><linearGradient id="sb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070c1f"/><stop offset="1" stop-color="#0f0b26"/></linearGradient>
<linearGradient id="swg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="sf"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs>
<g clip-path="url(#sf)"><rect width="{W}" height="{H}" fill="url(#sb)"/>
{t(40, 48, "TOOLKIT", 14, MUTED, "mono", 700, extra='letter-spacing="3"')}''']
    k = 0
    for i, (lab, col, items) in enumerate(rows):
        y = 80 + i * 50
        b.append(t(40, y + 21, lab, 13, col, "mono", 700, extra='letter-spacing="1.5"'))
        x = 220
        for it in items:
            w = len(it) * 8.9 + 34
            d = 0.15 + k * 0.045
            k += 1
            b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{d:.2f}s" dur=".5s" fill="freeze"/>'
                     f'<animateTransform attributeName="transform" type="translate" from="0 8" to="0 0" begin="{d:.2f}s" dur=".5s" fill="freeze"/>'
                     f'<rect x="{x}" y="{y}" width="{w:.0f}" height="32" rx="9" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".5"/>'
                     f'<circle cx="{x + 13}" cy="{y + 16}" r="3.5" fill="{col}"/>'
                     f'{t(x + 23, y + 21, it, 14, "#e6edff", "sans", 600)}</g>')
            x += w + 10
    b.append(f'<rect class="sw" x="0" y="0" width="240" height="{H}" fill="url(#swg)" transform="skewX(-20)"/>')
    b.append(f'</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="#8fb3ff" stroke-opacity=".2" stroke-width="1.5"/>')
    return svg(W, H, "".join(b), "Toolkit: Python, TypeScript, JavaScript, React, Next.js, FastAPI, PostgreSQL, RAG, multi-agent LLMs, PyTorch, Docker, GitHub Actions, ESP32 and more", css)


# ---------------------------------------------------------------- divider + footer
def divider(color=CYAN):
    W, H = 1200, 28
    return svg(W, H, f'''<defs><linearGradient id="d" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>
<line x1="0" y1="14" x2="{W}" y2="14" stroke="#8fb3ff" stroke-opacity=".18"/>
<rect y="12.5" width="220" height="3" rx="1.5" fill="url(#d)"><animateTransform attributeName="transform" type="translate" values="-220 0;{W} 0" dur="4s" repeatCount="indefinite"/></rect>
<circle cy="14" r="3" fill="{color}"><animateTransform attributeName="transform" type="translate" values="-110 0;{W + 110} 0" dur="4s" repeatCount="indefinite"/></circle>''', "divider")


def footer():
    W, H = 1200, 220
    rng = random.Random(3)
    rings = "".join(f'<circle cx="615" cy="159" r="20" fill="none" stroke="{CYAN}" stroke-width="1.5" opacity="0"><animate attributeName="r" values="20;420" dur="6s" begin="{i * 1.5}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values=".6;0" dur="6s" begin="{i * 1.5}s" repeatCount="indefinite"/></circle>' for i in range(4))
    b = f'''<defs><linearGradient id="fb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060a1a"/><stop offset="1" stop-color="#140a2c"/></linearGradient>
<clipPath id="ff"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs>
<g clip-path="url(#ff)"><rect width="{W}" height="{H}" fill="url(#fb)"/>{stars(rng, 70, W, H)}{rings}
<path d="M586 212 L600 182 L614 212 Z" fill="#8ea0c9"/>
<g transform="translate(600 180) rotate(-35)"><path d="M-30 0 A30 13 0 0 0 30 0 Z" fill="#dfe6f5"/><path d="M-30 0 A30 13 0 0 0 30 0" fill="none" stroke="#9fb0d6" stroke-width="1.5"/>
<path d="M0 0 V-24" stroke="#dfe6f5" stroke-width="2"/><circle cy="-26" r="3.5" fill="{CYAN}"/></g>
{t(600, 66, "Thanks for stopping by", 30, "#ffffff", "sans", 800, "middle")}
{t(600, 96, "star a repo you like, or open an issue to say hi", 15, MUTED, "sans", 500, "middle")}
{t(600, 126, "· · ·   end of transmission   · · ·", 12, CYAN, "mono", 600, "middle", 'letter-spacing="2"')}
</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="#8fb3ff" stroke-opacity=".2" stroke-width="1.5"/>'''
    return svg(W, H, b, "Thanks for stopping by", TWINKLE)


if __name__ == "__main__":
    (OUT / "hero.svg").write_text(hero(), encoding="utf-8")
    (OUT / "about.svg").write_text(about(), encoding="utf-8")
    (OUT / "missions.svg").write_text(missions(), encoding="utf-8")
    (OUT / "stack.svg").write_text(stack(), encoding="utf-8")
    (OUT / "divider.svg").write_text(divider(), encoding="utf-8")
    (OUT / "footer.svg").write_text(footer(), encoding="utf-8")
    for c in CARDS:
        card(*c)
    print("wrote", sorted(p.name for p in OUT.rglob("*.svg")))

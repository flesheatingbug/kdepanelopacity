#!/usr/bin/env python3
"""Generate the README mock-up images (SVG -> PNG via rsvg-convert).

All artwork is drawn here from simple shapes; no screenshots or third-party
images are used. Run:  python3 docs/make_images.py
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "Inter, 'Noto Sans', 'DejaVu Sans', sans-serif"


def wallpaper(w, h, uid):
    """An original dusk landscape: gradient sky, sun, layered hills, lake."""
    return f'''
  <defs>
    <linearGradient id="sky{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1b1f4a"/>
      <stop offset="0.45" stop-color="#6b3a78"/>
      <stop offset="0.75" stop-color="#e0766a"/>
      <stop offset="1" stop-color="#f4b36b"/>
    </linearGradient>
    <radialGradient id="sun{uid}" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#fff4d6"/>
      <stop offset="0.5" stop-color="#ffd38a" stop-opacity="0.9"/>
      <stop offset="1" stop-color="#ffb070" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="lake{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#d9826f"/>
      <stop offset="1" stop-color="#2a2450"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#sky{uid})"/>
  <circle cx="{w*0.62}" cy="{h*0.56}" r="{h*0.22}" fill="url(#sun{uid})"/>
  <circle cx="{w*0.62}" cy="{h*0.56}" r="{h*0.055}" fill="#fff1cf"/>
  <path d="M0 {h*0.62} L{w*0.12} {h*0.44} L{w*0.22} {h*0.55} L{w*0.34} {h*0.38} L{w*0.47} {h*0.58}
           L{w*0.58} {h*0.5} L{w*0.7} {h*0.6} L{w*0.82} {h*0.4} L{w*0.93} {h*0.52} L{w} {h*0.46} L{w} {h} L0 {h} Z"
        fill="#4a2d5e" opacity="0.85"/>
  <path d="M0 {h*0.7} L{w*0.1} {h*0.6} L{w*0.25} {h*0.68} L{w*0.4} {h*0.58} L{w*0.52} {h*0.69}
           L{w*0.75} {h*0.62} L{w*0.88} {h*0.7} L{w} {h*0.63} L{w} {h} L0 {h} Z" fill="#2e1f45"/>
  <rect x="0" y="{h*0.72}" width="{w}" height="{h*0.28}" fill="url(#lake{uid})"/>
  <rect x="{w*0.6}" y="{h*0.74}" width="{w*0.04}" height="3" fill="#ffe3b0" opacity="0.8"/>
  <rect x="{w*0.585}" y="{h*0.78}" width="{w*0.07}" height="3" fill="#ffe3b0" opacity="0.55"/>
  <rect x="{w*0.57}" y="{h*0.83}" width="{w*0.1}" height="3" fill="#ffe3b0" opacity="0.35"/>
  <path d="M0 {h*0.8} Q{w*0.15} {h*0.74} {w*0.3} {h*0.82} L{w*0.3} {h} L0 {h} Z" fill="#1a1430"/>
  <path d="M{w} {h*0.78} Q{w*0.85} {h*0.75} {w*0.75} {h*0.84} L{w*0.75} {h} L{w} {h} Z" fill="#1a1430"/>
'''


def panel(w, h, ph, opacity, clock="21:05"):
    """A bottom panel with made-up app icons and a tray."""
    y = h - ph
    colors = ["#5aa9ff", "#ff7a59", "#7bd88f", "#c792ea", "#ffcb6b", "#4dd0e1"]
    if w < 500:
        colors = colors[:4]
    n = len(colors)
    s = ph * 0.58
    gap = ph * 0.3
    total = n * s + (n - 1) * gap
    x0 = (w - total) / 2
    icons = []
    for i, c in enumerate(colors):
        x = x0 + i * (s + gap)
        iy = y + (ph - s) / 2
        icons.append(f'<rect x="{x:.1f}" y="{iy:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{s*0.24:.1f}" fill="{c}"/>')
        icons.append(f'<rect x="{x+s*0.28:.1f}" y="{iy+s*0.28:.1f}" width="{s*0.44:.1f}" height="{s*0.44:.1f}" rx="{s*0.1:.1f}" fill="#ffffff" opacity="0.55"/>')
        if i in (0, 2, 3):  # "running" indicator
            icons.append(f'<rect x="{x+s*0.35:.1f}" y="{y+ph-4:.1f}" width="{s*0.3:.1f}" height="2.5" rx="1.2" fill="#e8e8f0"/>')
    tray = []
    dots = 4 if w >= 500 else 0
    tx = w - ph * (2.6 + dots * 0.45)
    for i in range(dots):
        tray.append(f'<circle cx="{tx + i*ph*0.45:.1f}" cy="{y+ph/2:.1f}" r="{ph*0.12:.1f}" fill="#e8e8f0" opacity="0.85"/>')
    tray.append(f'<text x="{w - ph*0.35:.1f}" y="{y+ph*0.62:.1f}" text-anchor="end" font-family="{FONT}" '
                f'font-size="{ph*0.3:.1f}" fill="#f0f0f5">{clock}</text>')
    return f'''
  <rect x="0" y="{y}" width="{w}" height="{ph}" fill="#202026" opacity="{opacity}"/>
  <rect x="0" y="{y}" width="{w}" height="1" fill="#ffffff" opacity="{0.12*opacity+0.04:.2f}"/>
  {"".join(icons)}
  {"".join(tray)}
'''


def window(x, y, w, h, title, accent, uid):
    """A generic app window with made-up content."""
    bar = 30
    lines = []
    for i in range(6):
        lw = w * (0.75 - (i % 3) * 0.15)
        lines.append(f'<rect x="{x+20}" y="{y+bar+60+i*26}" width="{lw:.0f}" height="10" rx="5" fill="#3a3a46"/>')
    return f'''
  <g>
    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#26262e"/>
    <rect x="{x}" y="{y}" width="{w}" height="{bar}" fill="#1d1d24"/>
    <text x="{x+14}" y="{y+20}" font-family="{FONT}" font-size="13" fill="#c8c8d4">{title}</text>
    <circle cx="{x+w-18}" cy="{y+15}" r="5" fill="#ff6b6b"/>
    <circle cx="{x+w-36}" cy="{y+15}" r="5" fill="#ffcb6b"/>
    <circle cx="{x+w-54}" cy="{y+15}" r="5" fill="#7bd88f"/>
    <rect x="{x+20}" y="{y+bar+20}" width="{w*0.35:.0f}" height="18" rx="6" fill="{accent}" opacity="0.85"/>
    {"".join(lines)}
  </g>
'''


def label(x, y, text, size=22, anchor="start"):
    return (f'<rect x="{x-12 if anchor=="start" else x-len(text)*size*0.28-14}" y="{y-size-6}" '
            f'width="{len(text)*size*0.56+24}" height="{size+16}" rx="{(size+16)/2}" fill="#101018" opacity="0.72"/>'
            f'<text x="{x}" y="{y}" text-anchor="{anchor if anchor!="middle" else "middle"}" '
            f'font-family="{FONT}" font-weight="600" font-size="{size}" fill="#ffffff">{text}</text>')


def slider(x, y, w, pct, accent="#5aa9ff"):
    fill = w * pct / 100
    return f'''
  <rect x="{x}" y="{y-3}" width="{w}" height="6" rx="3" fill="#44444f"/>
  <rect x="{x}" y="{y-3}" width="{fill:.1f}" height="6" rx="3" fill="{accent}"/>
  <circle cx="{x+fill:.1f}" cy="{y}" r="9" fill="#f4f4f8" stroke="{accent}" stroke-width="2"/>
'''


def checkbox(x, y, text, on=True, size=14):
    box = (f'<rect x="{x}" y="{y-12}" width="16" height="16" rx="4" fill="{"#5aa9ff" if on else "none"}" '
           f'stroke="{"#5aa9ff" if on else "#8a8a99"}" stroke-width="1.5"/>')
    tick = f'<path d="M{x+4} {y-4} l3 3 l6 -7" stroke="#fff" stroke-width="2" fill="none"/>' if on else ""
    return box + tick + f'<text x="{x+26}" y="{y+1}" font-family="{FONT}" font-size="{size}" fill="#dcdce6">{text}</text>'


def presets(x, y, w, active):
    vals = [0, 25, 50, 75, 100]
    bw = w / 5
    out = []
    for i, v in enumerate(vals):
        bx = x + i * bw
        if v == active:
            out.append(f'<rect x="{bx+2:.1f}" y="{y-16}" width="{bw-4:.1f}" height="24" rx="5" fill="#5aa9ff" opacity="0.3"/>')
        out.append(f'<text x="{bx+bw/2:.1f}" y="{y+1}" text-anchor="middle" font-family="{FONT}" font-size="12.5" '
                   f'fill="#dcdce6">{v}%</text>')
    return "".join(out)


def popup(x, y, normal, maxed):
    w, h = 360, 400
    p = 22
    iw = w - 2 * p
    return f'''
  <g>
    <rect x="{x+4}" y="{y+6}" width="{w}" height="{h}" rx="12" fill="#000" opacity="0.35"/>
    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#25252d" stroke="#3a3a46"/>
    <text x="{x+p}" y="{y+36}" font-family="{FONT}" font-weight="600" font-size="17" fill="#f2f2f7">Panel opacity</text>
    <rect x="{x+w-p-40}" y="{y+22}" width="40" height="20" rx="10" fill="#5aa9ff"/>
    <circle cx="{x+w-p-10}" cy="{y+32}" r="7.5" fill="#fff"/>

    <text x="{x+p}" y="{y+74}" font-family="{FONT}" font-size="14" fill="#dcdce6">Normal</text>
    <text x="{x+w-p}" y="{y+74}" text-anchor="end" font-family="{FONT}" font-weight="700" font-size="14" fill="#f2f2f7">{normal}%</text>
    {slider(x+p, y+96, iw, normal)}
    {presets(x+p, y+128, iw, normal)}

    {checkbox(x+p, y+168, "Different level when a window is maximised")}
    {checkbox(x+p+20, y+196, "…or touches the panel (tiled windows)")}

    <text x="{x+p}" y="{y+232}" font-family="{FONT}" font-size="14" fill="#dcdce6">Window maximised or touching</text>
    <text x="{x+w-p}" y="{y+232}" text-anchor="end" font-family="{FONT}" font-weight="700" font-size="14" fill="#f2f2f7">{maxed}%</text>
    {slider(x+p, y+254, iw, maxed)}
    {presets(x+p, y+286, iw, maxed)}

    {checkbox(x+p, y+326, "Turn off blur behind the panel")}
    <text x="{x+p}" y="{y+352}" font-family="{FONT}" font-size="11.5" fill="#9a9aa8">Using the normal level right now.</text>
    {checkbox(x+p, y+382, "Show icon in panel", on=False)}
  </g>
'''


def logo(size, x=0, y=0, uid="L"):
    s = size
    side = s * 0.58
    sw = s * 0.055
    return f'''
  <defs>
    <linearGradient id="fill{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#5aa9ff"/>
      <stop offset="1" stop-color="#c792ea"/>
    </linearGradient>
  </defs>
  <rect x="{x+s*0.12}" y="{y+s*0.12}" width="{side}" height="{side}" rx="{s*0.1}" fill="none"
        stroke="#8fa3c8" stroke-width="{sw}" stroke-dasharray="{sw*1.6} {sw*1.1}"/>
  <rect x="{x+s*0.30}" y="{y+s*0.30}" width="{side}" height="{side}" rx="{s*0.1}" fill="url(#fill{uid})"
        fill-opacity="0.85" stroke="#ffffff" stroke-opacity="0.9" stroke-width="{sw*0.6}"/>
'''


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


def render(name, w, h, body, scale=2):
    path_svg = os.path.join(HERE, name + ".svg")
    path_png = os.path.join(HERE, name + ".png")
    with open(path_svg, "w") as f:
        f.write(svg(w, h, body))
    subprocess.run(["rsvg-convert", "-w", str(w * scale), "-h", str(h * scale),
                    "-o", path_png, path_svg], check=True)
    os.remove(path_svg)
    print("wrote", path_png)


def main():
    # 1) Icon
    with open(os.path.join(HERE, "icon.svg"), "w") as f:
        f.write(svg(256, 256, logo(256)))
    subprocess.run(["rsvg-convert", "-w", "256", "-h", "256", "-o",
                    os.path.join(HERE, "icon.png"), os.path.join(HERE, "icon.svg")], check=True)
    print("wrote icon.svg / icon.png")

    # 2) Hero: transparent panel with the popup open
    W, H, PH = 1280, 720, 48
    body = wallpaper(W, H, "a") + panel(W, H, PH, 0.30) + popup(W - 380, H - PH - 412, 30, 100)
    body += label(40, 66, "Panel at 30% — wallpaper shows through, no blur")
    render("hero", W, H, body)

    # 3) Before / after: empty desktop vs tiled windows
    w, h, ph = 640, 400, 40
    left = wallpaper(w, h, "b") + panel(w, h, ph, 0.30) + label(24, 46, "No windows → 30%", 20)
    right = (wallpaper(w, h, "c")
             + window(0, 0, w // 2, h - ph, "Files", "#5aa9ff", "w1")
             + window(w // 2, 0, w // 2, h - ph, "Editor", "#c792ea", "w2")
             + '<rect x="319" y="0" width="2" height="360" fill="#000" opacity="0.4"/>'
             + panel(w, h, ph, 1.0)
             + label(24, 330, "Tiled windows touch it → 100%", 20))
    gap = 24
    body = (f'<rect width="{w*2+gap}" height="{h}" fill="#ffffff" fill-opacity="0"/>'
            f'<svg x="0" y="0" width="{w}" height="{h}" overflow="hidden">{left}</svg>'
            f'<svg x="{w+gap}" y="0" width="{w}" height="{h}" overflow="hidden">{right}</svg>')
    render("adaptive", w * 2 + gap, h, body)

    # 4) Opacity range strip: the same panel at 0 / 50 / 100%
    sw, sh, sph = 420, 150, 40
    parts = []
    for i, pct in enumerate([0, 50, 100]):
        uid = f"s{i}"
        inner = wallpaper(sw, sh * 3, uid)  # taller wallpaper, cropped to its bottom
        inner = f'<g transform="translate(0,{-sh*2})">{inner}</g>' + panel(sw, sh, sph, pct / 100)
        inner += label(18, 38, f"{pct}%", 18)
        parts.append(f'<svg x="{i*(sw+16)}" y="0" width="{sw}" height="{sh}" overflow="hidden">{inner}</svg>')
    render("range", sw * 3 + 32, sh, "".join(parts))


if __name__ == "__main__":
    main()

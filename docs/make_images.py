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


ICON_DIR = os.path.join(HERE, "icons")
_icon_cache = {}


def icon(name, x, y, size, recolor=None):
    """Embed a Breeze icon (LGPL-3, see docs/icons/COPYING-ICONS) as an <image>."""
    import base64
    import re
    key = (name, recolor)
    if key not in _icon_cache:
        with open(os.path.join(ICON_DIR, name + ".svg")) as f:
            data = f.read()
        if recolor:
            data = re.sub(r"color:\s*#[0-9a-fA-F]{6}", "color:" + recolor, data)
        _icon_cache[key] = base64.b64encode(data.encode()).decode()
    return (f'<image x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" '
            f'href="data:image/svg+xml;base64,{_icon_cache[key]}"/>')


# Pinned apps on the taskbar (all Breeze icons); True = running
TASKBAR = [
    ("start-here-kde-plasma", False),
    ("system-file-manager", True),
    ("internet-web-browser", True),
    ("utilities-terminal", True),
    ("plasmadiscover", False),
    ("kate", False),
    ("systemsettings", False),
    ("spectacle", False),
]
TRAY = ["klipper-symbolic", "update-none", "network-wired-activated", "audio-volume-high"]
PANEL_RGB = "#1c1c1f"


def panel(w, h, ph, opacity, clock="22:05", date="28/11/2026"):
    """Windows 11-style centred taskbar like the Windows-Modern KDE theme."""
    y = h - ph
    apps = TASKBAR if w >= 900 else (TASKBAR[:6] if w >= 500 else TASKBAR[:5])
    tray = TRAY if w >= 900 else TRAY[1:]
    s = ph * 0.54
    gap = ph * 0.36
    total = len(apps) * s + (len(apps) - 1) * gap
    x0 = (w - total) / 2
    out = [f'<rect x="0" y="{y}" width="{w}" height="{ph}" fill="{PANEL_RGB}" opacity="{opacity:.3f}"/>',
           f'<rect x="0" y="{y}" width="{w}" height="1" fill="#ffffff" opacity="{0.05 + 0.05*opacity:.3f}"/>']
    for i, (name, running) in enumerate(apps):
        x = x0 + i * (s + gap)
        iy = y + (ph - s) / 2 - ph * 0.03
        if name == "start-here-kde-plasma":
            out.append(icon(name, x, iy, s, recolor="#e6e6e6"))
        else:
            out.append(icon(name, x, iy, s))
        if running:
            out.append(f'<rect x="{x + s*0.34:.1f}" y="{y + ph - 4:.1f}" width="{s*0.32:.1f}" height="2.4" '
                       f'rx="1.2" fill="#c8c8d0"/>')
    if w >= 500:
        ts = ph * 0.38
        tx = w - ph * 2.35 - len(tray) * (ts + ph * 0.22)
        out.append(f'<path d="M{tx - ph*0.38:.1f} {y + ph*0.56:.1f} l{ph*0.1:.1f} {-ph*0.1:.1f} l{ph*0.1:.1f} {ph*0.1:.1f}" '
                   f'stroke="#e6e6e6" stroke-width="1.4" fill="none"/>')
        for i, name in enumerate(tray):
            out.append(icon(name, tx + i * (ts + ph * 0.22), y + (ph - ts) / 2, ts, recolor="#e6e6e6"))
    out.append(f'<text x="{w - ph*0.3:.1f}" y="{y + ph*0.44:.1f}" text-anchor="end" font-family="{FONT}" '
               f'font-size="{ph*0.24:.1f}" fill="#e6e6e6">{clock}</text>')
    out.append(f'<text x="{w - ph*0.3:.1f}" y="{y + ph*0.76:.1f}" text-anchor="end" font-family="{FONT}" '
               f'font-size="{ph*0.24:.1f}" fill="#bdbdc4">{date}</text>')
    return "".join(out)


def window(x, y, w, h, title, accent, uid):
    """A generic dark app window with Windows-style caption buttons."""
    bar = 32
    lines = []
    for i in range(6):
        lw = w * (0.72 - (i % 3) * 0.14)
        lines.append(f'<rect x="{x+22}" y="{y+bar+62+i*26}" width="{lw:.0f}" height="9" rx="4.5" fill="#34343a"/>')
    bx = x + w
    return f'''
  <g>
    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#232327"/>
    <rect x="{x}" y="{y}" width="{w}" height="{bar}" fill="#1b1b1e"/>
    <text x="{x + w/2:.0f}" y="{y+21}" text-anchor="middle" font-family="{FONT}" font-size="12.5" fill="#c9c9d1">{title}</text>
    <rect x="{bx-120}" y="{y+16}" width="10" height="1.4" fill="#d0d0d6"/>
    <rect x="{bx-80}" y="{y+11}" width="10" height="10" fill="none" stroke="#d0d0d6" stroke-width="1.3"/>
    <path d="M{bx-40} {y+11} l10 10 M{bx-30} {y+11} l-10 10" stroke="#d0d0d6" stroke-width="1.3"/>
    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#3a3a40"/>
    <rect x="{x+22}" y="{y+bar+22}" width="{w*0.32:.0f}" height="18" rx="6" fill="{accent}" opacity="0.85"/>
    {"".join(lines)}
  </g>
'''


def label(x, y, text, size=22, anchor="start"):
    return (f'<rect x="{x-12 if anchor=="start" else x-len(text)*size*0.28-14}" y="{y-size-6}" '
            f'width="{len(text)*size*0.56+24}" height="{size+16}" rx="{(size+16)/2}" fill="#101018" opacity="0.72"/>'
            f'<text x="{x}" y="{y}" text-anchor="{anchor if anchor!="middle" else "middle"}" '
            f'font-family="{FONT}" font-weight="600" font-size="{size}" fill="#ffffff">{text}</text>')


def slider(x, y, w, pct, accent="#93a8f4"):
    fill = w * pct / 100
    return f'''
  <rect x="{x}" y="{y-2}" width="{w}" height="4" rx="2" fill="#4a4a50"/>
  <rect x="{x}" y="{y-2}" width="{fill:.1f}" height="4" rx="2" fill="{accent}"/>
  <circle cx="{x+fill:.1f}" cy="{y}" r="8" fill="#2a2a2e" stroke="{accent}" stroke-width="2"/>
'''


def checkbox(x, y, text, on=True, size=14):
    box = (f'<rect x="{x}" y="{y-12}" width="16" height="16" rx="4" fill="{"#93a8f4" if on else "none"}" '
           f'stroke="{"#93a8f4" if on else "#8a8a92"}" stroke-width="1.5"/>')
    tick = f'<path d="M{x+4} {y-4} l3 3 l6 -7" stroke="#1c1c1f" stroke-width="2" fill="none"/>' if on else ""
    return box + tick + f'<text x="{x+26}" y="{y+1}" font-family="{FONT}" font-size="{size}" fill="#dcdce6">{text}</text>'


def presets(x, y, w, active):
    vals = [0, 25, 50, 75, 100]
    bw = w / 5
    out = []
    for i, v in enumerate(vals):
        bx = x + i * bw
        if v == active:
            out.append(f'<rect x="{bx+4:.1f}" y="{y-16}" width="{bw-8:.1f}" height="24" rx="5" fill="#93a8f4" opacity="0.32"/>')
        out.append(f'<text x="{bx+bw/2:.1f}" y="{y+1}" text-anchor="middle" font-family="{FONT}" font-size="12.5" '
                   f'fill="#dcdce6">{v}%</text>')
    return "".join(out)


POPUP_F = 0.45            # scale from the measured screenshot (crop px) to image units
POPUP_W = 1135 * POPUP_F
POPUP_H = 655 * POPUP_F


def popup(x, y, normal, maxed, maxed_active=False, status=None):
    """The widget's real popup (standard Plasma controls, Windows-Modern dark
    theme), laid out from measurements of a screenshot of it."""
    f = POPUP_F
    def X(v): return x + (v - 25) * f
    def Y(v): return y + (v - 25) * f
    fs = lambda v: v * f
    text, dim, pill, line = "#e4e4ea", "#73737d", "#bcc5ee", "#6c6d75"
    out = [f'<rect x="{x}" y="{y}" width="{POPUP_W:.1f}" height="{POPUP_H:.1f}" rx="{fs(10):.1f}" fill="#15171d"/>',
           f'<rect x="{x}" y="{y + POPUP_H - fs(12):.1f}" width="{POPUP_W:.1f}" height="{fs(12):.1f}" fill="#15171d"/>']

    def t(xv, yv, s_, size, color=text, anchor="start", weight="400"):
        out.append(f'<text x="{X(xv):.1f}" y="{Y(yv):.1f}" text-anchor="{anchor}" font-family="{FONT}" '
                   f'font-weight="{weight}" font-size="{fs(size):.1f}" fill="{color}">{s_}</text>')

    def slider_(yv, pct):
        x0, x1 = 48, 1138
        hx = x0 + (x1 - x0) * pct / 100
        out.append(f'<rect x="{X(x0):.1f}" y="{Y(yv) - fs(1.5):.1f}" width="{(x1-x0)*f:.1f}" height="{fs(3):.1f}" fill="{line}"/>')
        if pct > 0:
            out.append(f'<rect x="{X(x0):.1f}" y="{Y(yv) - fs(2.5):.1f}" width="{(hx-x0)*f:.1f}" height="{fs(5):.1f}" '
                       f'rx="{fs(2.5):.1f}" fill="{pill}"/>')
        out.append(f'<circle cx="{X(hx):.1f}" cy="{Y(yv):.1f}" r="{fs(12):.1f}" fill="#212229" stroke="#3a3b44" stroke-width="{fs(2):.1f}"/>')

    def presets_(yv, active):
        centres = [121, 321, 545, 767, 1015]
        cells = [(35, 210), (230, 412), (455, 635), (677, 857), (878, 1153)]
        for v, cx, (c0, c1) in zip([0, 25, 50, 75, 100], centres, cells):
            if v == active:
                out.append(f'<rect x="{X(c0):.1f}" y="{Y(yv - 26):.1f}" width="{(c1-c0)*f:.1f}" height="{fs(52):.1f}" '
                           f'rx="{fs(9):.1f}" fill="{pill}"/>')
                t(cx, yv + 9, f"{v}%", 25, "#d8ddf6", "middle")
            else:
                t(cx, yv + 9, f"{v}%", 25, text, "middle")

    def check_(x0, yv, label):
        out.append(f'<rect x="{X(x0):.1f}" y="{Y(yv - 15):.1f}" width="{fs(30):.1f}" height="{fs(30):.1f}" rx="{fs(4):.1f}" '
                   f'fill="#2a2c36" stroke="#6f7286" stroke-width="{fs(2):.1f}"/>')
        out.append(f'<path d="M{X(x0+7):.1f} {Y(yv):.1f} l{fs(6):.1f} {fs(7):.1f} l{fs(11):.1f} {fs(-14):.1f}" '
                   f'stroke="#c9cff0" stroke-width="{fs(3):.1f}" fill="none" stroke-linecap="round"/>')
        t(x0 + 40, yv + 9, label, 26)

    def empty_check_(x0, yv, label):
        out.append(f'<rect x="{X(x0):.1f}" y="{Y(yv - 15):.1f}" width="{fs(30):.1f}" height="{fs(30):.1f}" rx="{fs(4):.1f}" '
                   f'fill="#1d1f27" stroke="#5a5c68" stroke-width="{fs(2):.1f}"/>')
        t(x0 + 40, yv + 9, label, 26)

    # Title + switch (on)
    t(35, 68, "Panel opacity", 30)
    out.append(f'<rect x="{X(1073):.1f}" y="{Y(41):.1f}" width="{fs(72):.1f}" height="{fs(30):.1f}" rx="{fs(15):.1f}" fill="#6c7189"/>')
    out.append(f'<circle cx="{X(1124):.1f}" cy="{Y(56):.1f}" r="{fs(20):.1f}" fill="#1c1d24" stroke="#2c2e38" stroke-width="{fs(2):.1f}"/>')

    t(35, 122, "Normal", 26)
    t(1152, 122, f"{normal}%", 26, text, "end", "700")
    slider_(143, normal)
    presets_(185, normal)

    check_(35, 245, "Different level when a window is maximised")
    check_(70, 297, "…or touches the panel (tiled windows)")

    t(35, 357, "Window maximised or touching", 26)
    t(1152, 357, f"{maxed}%", 26, text, "end", "700")
    slider_(379, maxed)
    presets_(421, maxed)

    check_(35, 481, "Turn off blur behind the panel")
    t(35, 536, "A window is maximised or touching — using that level." if maxed_active
          else "Using the normal level right now.", 22, dim)
    t(35, 584, status or f"Status: panel found · 0 windows · maximised no · touching no · show desktop off · now {normal}%", 22, dim)
    empty_check_(35, 632, "Show icon in panel")
    return "".join(out)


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
    body = wallpaper(W, H, "a") + panel(W, H, PH, 0.30) + popup(int(W * 0.36) - 200, H - PH - POPUP_H, 30, 100)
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


# ---------------------------------------------------------------------------
# Animated demo GIF
# ---------------------------------------------------------------------------
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def demo_frames(fps=12):
    """Yield (svg_body, caption) per frame."""
    W, H, PH = 1280, 720, 48
    LOW, HIGH = 30, 100

    def frame(opacity_pct, slide=None, pop=None, caption=""):
        body = wallpaper(W, H, "d")
        if slide is not None:  # 0 = off-screen, 1 = tiled in place
            k = ease(slide)
            lx = lerp(-W / 2 - 20, 0, k)
            rx = lerp(W + 20, W / 2, k)
            body += window(lx, 0, W // 2, H - PH, "Files", "#5aa9ff", "g1")
            body += window(rx, 0, W // 2, H - PH, "Editor", "#c792ea", "g2")
        body += panel(W, H, PH, opacity_pct / 100)
        if pop is not None:
            normal, alpha = pop
            body += f'<g opacity="{alpha:.2f}">' + popup(int(W * 0.36) - 200, H - PH - POPUP_H, int(round(normal)), HIGH) + '</g>'
        if caption:
            # bottom-right, clear of the popup (left of centre) and the window titles
            body += label(W - 52 - len(caption) * 22 * 0.56, H - PH - 34, caption)
        return body

    seq = []
    def hold(n, *a, **k):
        for _ in range(n):
            seq.append(frame(*a, **k))

    s = fps
    # 1. empty desktop
    hold(int(s * 1.4), LOW, caption="No windows: panel at 30%")
    # 2. windows tile in
    for i in range(int(s * 0.9)):
        seq.append(frame(LOW, slide=i / (s * 0.9 - 1), caption="Tiling two windows…"))
    # 3. panel fades up
    for i in range(int(s * 0.6)):
        seq.append(frame(lerp(LOW, HIGH, ease(i / (s * 0.6 - 1))), slide=1,
                         caption="Tiled windows touch it: 100%"))
    hold(int(s * 1.4), HIGH, slide=1, caption="Tiled windows touch it: 100%")
    # 4. windows leave, panel fades down
    for i in range(int(s * 0.9)):
        t = i / (s * 0.9 - 1)
        seq.append(frame(lerp(HIGH, LOW, ease(t)), slide=1 - t, caption="Back to 30%"))
    hold(int(s * 0.8), LOW, caption="Back to 30%")
    # 5. popup appears, slider drags 30 -> 0 -> 70 -> 30
    for i in range(int(s * 0.4)):
        seq.append(frame(LOW, pop=(LOW, ease(i / (s * 0.4 - 1))), caption="Drag to any level"))
    path = [(LOW, 0), (0, 0.9), (70, 1.4), (LOW, 0.9)]
    cur = LOW
    for target, dur in path[1:]:
        n = max(1, int(s * dur))
        start = cur
        for i in range(n):
            v = lerp(start, target, ease(i / (n - 1) if n > 1 else 1))
            seq.append(frame(v, pop=(v, 1), caption=f"Drag to any level: {int(round(v))}%"))
        cur = target
        hold(int(s * 0.35), cur, pop=(cur, 1), caption=f"Drag to any level: {cur}%")
    for i in range(int(s * 0.4)):
        seq.append(frame(LOW, pop=(LOW, 1 - ease(i / (s * 0.4 - 1))), caption="Drag to any level: 30%"))
    return seq, W, H


def make_gif(scale=0.75, fps=12):
    import tempfile
    from PIL import Image
    seq, W, H = demo_frames(fps)
    ow, oh = int(W * scale), int(H * scale)
    frames = []
    with tempfile.TemporaryDirectory() as td:
        for i, body in enumerate(seq):
            sp = os.path.join(td, f"{i:04d}.svg")
            pp = os.path.join(td, f"{i:04d}.png")
            with open(sp, "w") as f:
                f.write(svg(W, H, body))
            subprocess.run(["rsvg-convert", "-w", str(ow), "-h", str(oh), "-o", pp, sp], check=True)
            frames.append(Image.open(pp).convert("RGB"))
    # One shared palette, built from a sample of every scene, keeps the file
    # small and avoids colour flicker between frames.
    sample = frames[::6]
    sheet = Image.new("RGB", (ow, oh * len(sample)))
    for k, f in enumerate(sample):
        sheet.paste(f, (0, oh * k))
    base = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, kmeans=2)
    pal = [f.quantize(palette=base, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
    out = os.path.join(HERE, "demo.gif")
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=int(1000 / fps),
                loop=0, optimize=True, disposal=1)
    print("wrote", out, len(frames), "frames")


if __name__ == "__main__" and os.environ.get("MAKE_GIF", "1") == "1":
    make_gif()

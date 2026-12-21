"""Generate the Windows 95 installer-style SVG assets for the GitHub profile README.

Usage:  python3 scripts/gen.py            (writes into assets/)
        python3 scripts/gen.py OUT_DIR

Pure standard library. Bitmaps in scripts/img/ are embedded as data URIs so the
SVGs render on GitHub (README images cannot load external files or fonts).
Skill logos come from scripts/icons/.
"""
import base64, os, re, sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets")
ICONS = os.path.join(HERE, "icons")
IMG = os.path.join(HERE, "img")
os.makedirs(OUT, exist_ok=True)

# ---------- palette (from the portfolio's DESIGN.md) ----------
TEAL, FACE, LIGHT, HI, SHADOW, DARK = "#008080", "#c0c0c0", "#dfdfdf", "#ffffff", "#808080", "#0a0a0a"
NAVY, NAVY_HI, FOLDER, INK2 = "#000080", "#1a3fb0", "#ffd34d", "#2b2b2b"
# Arial and Liberation Sans share metrics, so local renders match GitHub's.
SANS = "Arial, Helvetica, 'Liberation Sans', sans-serif"
W = 840  # every wide asset is 840 wide, about a GitHub README column


def data_uri(name):
    raw = open(os.path.join(IMG, name), "rb").read()
    return "data:image/png;base64," + base64.b64encode(raw).decode()


BANNER, AVATAR, FAVICON = data_uri("banner.png"), data_uri("avatar.png"), data_uri("favicon.png")


def svg_open(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{SANS}">'
            f'<defs><linearGradient id="tb" x1="0" x2="1"><stop offset="0" stop-color="{NAVY}"/>'
            f'<stop offset="1" stop-color="{NAVY_HI}"/></linearGradient></defs>')


def text(x, y, s, size=15, weight="normal", fill=DARK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def image(x, y, w, h, uri, pixelated=False):
    style = ' style="image-rendering:pixelated"' if pixelated else ""
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{uri}" xlink:href="{uri}"{style}/>'


def banner_column(x, y, h):
    """The dithered banner, bottom-aligned so the avatar in it always shows."""
    return (f'<svg x="{x}" y="{y}" width="96" height="{h}" viewBox="0 {360-h} 96 {h}">'
            + image(0, 0, 96, 360, BANNER) + '</svg>')


# ---------- Win95 bevels: four 1-unit lines, square corners ----------
def raised(x, y, w, h, u=2, face=FACE):
    return (f'<g shape-rendering="crispEdges"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{DARK}"/>'
            f'<rect x="{x}" y="{y}" width="{w-u}" height="{h-u}" fill="{HI}"/>'
            f'<rect x="{x+u}" y="{y+u}" width="{w-2*u}" height="{h-2*u}" fill="{SHADOW}"/>'
            f'<rect x="{x+u}" y="{y+u}" width="{w-3*u}" height="{h-3*u}" fill="{LIGHT}"/>'
            f'<rect x="{x+2*u}" y="{y+2*u}" width="{w-4*u}" height="{h-4*u}" fill="{face}"/></g>')


def sunken(x, y, w, h, u=2, face=HI):
    return (f'<g shape-rendering="crispEdges"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{HI}"/>'
            f'<rect x="{x}" y="{y}" width="{w-u}" height="{h-u}" fill="{SHADOW}"/>'
            f'<rect x="{x+u}" y="{y+u}" width="{w-2*u}" height="{h-2*u}" fill="{LIGHT}"/>'
            f'<rect x="{x+u}" y="{y+u}" width="{w-3*u}" height="{h-3*u}" fill="{DARK}"/>'
            f'<rect x="{x+2*u}" y="{y+2*u}" width="{w-4*u}" height="{h-4*u}" fill="{face}"/></g>')


def groove(x, y, w):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="2" fill="{SHADOW}" shape-rendering="crispEdges"/>'
            f'<rect x="{x}" y="{y+2}" width="{w}" height="2" fill="{HI}" shape-rendering="crispEdges"/>')


def button(x, y, w, label, default=False, disabled=False, h=32):
    s = []
    if default:  # the default button gets an extra black frame
        s.append(f'<rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" fill="{DARK}"/>')
    s.append(raised(x, y, w, h))
    cx, cy = x + w / 2, y + h / 2 + 5
    if disabled:  # embossed grey text
        s.append(text(cx + 1, cy + 1, label, 14, "bold", HI, "middle"))
        s.append(text(cx, cy, label, 14, "bold", SHADOW, "middle"))
    else:
        s.append(text(cx, cy, label, 14, "bold", DARK, "middle"))
    return "".join(s)


def caption_buttons(right, y):
    """_ [] x, drawn as shapes so they do not depend on a font."""
    bw, bh = 22, 20
    a, b, c = right - 3 * bw - 2, right - 2 * bw - 2, right - bw
    s = [raised(x, y, bw, bh, 1) for x in (a, b, c)]
    s.append(f'<rect x="{a+6}" y="{y+13}" width="9" height="3" fill="{DARK}"/>')
    s.append(f'<rect x="{b+5}" y="{y+4}" width="11" height="11" fill="none" stroke="{DARK}" stroke-width="2"/>'
             f'<rect x="{b+5}" y="{y+4}" width="11" height="3" fill="{DARK}"/>')
    s.append(f'<path d="M{c+6} {y+5}L{c+16} {y+15}M{c+16} {y+5}L{c+6} {y+15}" stroke="{DARK}" stroke-width="2.4"/>')
    return "".join(s)


def window(x, y, w, h, title, right_label=""):
    """A raised dialog with an active navy title bar. Returns (svg, y below the title bar)."""
    s = [raised(x, y, w, h)]
    tx, ty, tw, th = x + 6, y + 6, w - 12, 30
    s.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" fill="url(#tb)"/>')
    s.append(image(tx + 5, ty + 4, 22, 22, FAVICON))
    s.append(text(tx + 34, ty + 21, title, 15, "bold", HI))
    if right_label:
        s.append(text(tx + tw - 84, ty + 21, right_label, 13, "normal", LIGHT, "end"))
    s.append(caption_buttons(tx + tw - 4, ty + 5))
    return "".join(s), ty + th


def page_header(top, heading, sub):
    """White band of an interior wizard page: heading, subtitle, avatar icon, groove."""
    return (f'<rect x="6" y="{top+2}" width="{W-12}" height="78" fill="{HI}"/>'
            + text(26, top + 33, heading, 22, "900") + text(26, top + 59, sub, 14, "normal", INK2)
            + image(W - 78, top + 11, 58, 58, AVATAR) + groove(6, top + 80, W - 12))


# ---------- 1. header: the Welcome dialog ----------
def header():
    H = 448
    s = [svg_open(W, H), f'<rect width="{W}" height="{H}" fill="{TEAL}"/>']
    wx, wy, ww, wh = 20, 18, W - 40, H - 36
    s.append(f'<rect x="{wx+8}" y="{wy+8}" width="{ww}" height="{wh}" fill="#000" opacity=".35"/>')
    win, top = window(wx, wy, ww, wh, "Houssein Setup")
    s.append(win)
    by = top + 4
    s.append(banner_column(wx + 6, by, wy + wh - 6 - by))
    cx = wx + 6 + 96 + 26
    s.append(text(cx, top + 52, "Welcome to the Houssein", 32, "900"))
    s.append(text(cx, top + 90, "Elyatim Setup Wizard", 32, "900"))
    lead = ["This program will install Houssein Elyatim,",
            "a computer engineering student at ENSI,",
            "Universit\u00e9 de la Manouba, Tunisia, on your computer.",
            "He builds systems that connect hardware,",
            "servers and people."]
    for i, line in enumerate(lead):
        s.append(text(cx, top + 132 + i * 24, line, 17))
    s.append(text(cx, top + 270, "It is strongly recommended that you close all other", 13, "normal", INK2))
    s.append(text(cx, top + 288, "portfolio tabs before continuing.", 13, "normal", INK2))
    ax, ay = wx + ww - 222, top + 38
    s.append(sunken(ax, ay, 196, 196, 2, "#ffffe1"))
    s.append(image(ax + 14, ay + 14, 168, 168, AVATAR))
    s.append(text(ax + 98, ay + 218, "Tip: boop the developer.", 12, "normal", INK2, "middle"))
    gy = wy + wh - 62
    s.append(groove(cx, gy, wx + ww - 22 - cx))
    right = wx + ww - 22
    s.append(button(right - 92, gy + 16, 92, "Cancel"))
    s.append(button(right - 92 - 12 - 92, gy + 16, 92, "Next >", default=True))
    s.append(button(right - 92 - 12 - 92 - 4 - 92, gy + 16, 92, "< Back", disabled=True))
    s.append('</svg>')
    return "".join(s)


# ---------- 2. step headers (interior wizard pages) ----------
def step_header(step, heading, sub):
    H = 124
    s = [svg_open(W, H)]
    win, top = window(0, 0, W, H, "Houssein Setup", step)
    s.append(win)
    s.append(page_header(top, heading, sub))
    s.append('</svg>')
    return "".join(s)


# ---------- 3. Installing: skills dialog with a block progress bar ----------
def load_icon(name, prefix):
    raw = open(os.path.join(ICONS, f"{name}.svg")).read()
    raw = re.sub(r'<\?xml[^>]*>', '', raw)
    raw = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', raw)
    raw = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', raw)
    raw = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', raw)
    raw = re.sub(r'^\s*<svg[^>]*>', '', raw.strip(), count=1)
    return raw[:-len('</svg>')] if raw.endswith('</svg>') else raw


# Same skills as the previous profile (hotbar + inventory), grouped into folders.
SKILLS = [
    ("Languages", [("py", "Python"), ("cs", "C#"), ("cpp", "C++"), ("ts", "TypeScript"), ("js", "JavaScript"),
                   ("html", "HTML"), ("css", "CSS"), ("postgres", "SQL"), ("git", "Git")]),
    ("Frameworks", [("nestjs", "NestJS"), ("dotnet", ".NET"), ("fastapi", "FastAPI"), ("django", "Django"),
                    ("nextjs", "Next.js"), ("react", "React / React Native"), ("express", "Express"),
                    ("tailwind", "Tailwind CSS"), ("threejs", "Three.js")]),
    ("Cloud, DevOps, Data", [("aws", "AWS"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
                             ("githubactions", "GitHub Actions"), ("prometheus", "Prometheus"), ("grafana", "Grafana"),
                             ("postgres", "PostgreSQL"), ("mongodb", "MongoDB"), ("redis", "Redis")]),
    ("Messaging, Tools", [("rabbitmq", "RabbitMQ"), ("github", "GitHub"), ("vercel", "Vercel"), ("figma", "Figma"),
                          ("postman", "Postman"), ("ps", "Photoshop")]),
]


def folder_icon(x, y):
    return (f'<path d="M{x} {y+2}h7l2 2h9v12H{x}z" fill="{FOLDER}" stroke="{DARK}" stroke-width="1"/>'
            f'<path d="M{x} {y+6}h18" stroke="#b8901a" stroke-width="1"/>')


def installing():
    BLOCKS, ROW, STEP = 30, 30, 0.35
    rows = max(len(items) for _, items in SKILLS)
    def slug(name):
        name = name.lower().replace("c#", "csharp").replace("c++", "cpp").replace(".net", "dotnet")
        return re.sub(r'[^a-z0-9]+', '_', name).strip('_')
    files = [f"{g.split(',')[0].lower()}\\{slug(n)}.dll" for g, items in SKILLS for _, n in items]
    n = len(files)
    period = (n + 4) * STEP          # the last 4 steps show "complete"
    end = 100 * n / (n + 4)
    top = 36  # bottom of the title bar, see window()
    bx, by, bw, bh = 20, top + 132, W - 40 - 66, 30
    # Static state (what non-animating viewers show) is "complete". On GitHub the CSS
    # replays the copy: one file name per step while a cover slides off the blocks.
    css = ('<style>'
           f'.f{{opacity:0;animation:cur {period:.2f}s steps(1) infinite}}'
           f'@keyframes cur{{0%{{opacity:1}}{100/(n+4):.3f}%{{opacity:0}}100%{{opacity:0}}}}'
           f'.done{{animation:done {period:.2f}s steps(1) infinite}}'
           f'@keyframes done{{0%{{opacity:0}}{end:.3f}%{{opacity:1}}100%{{opacity:1}}}}'
           f'.cover{{transform:translateX({bw}px);animation:wipe {period:.2f}s steps({BLOCKS},end) infinite}}'
           f'@keyframes wipe{{0%{{transform:translateX(0)}}{end:.3f}%{{transform:translateX({bw}px)}}100%{{transform:translateX({bw}px)}}}}'
           '</style>')
    H = 236 + 54 + rows * ROW + 72
    s = [svg_open(W, H), css, f'<defs><clipPath id="bar"><rect x="{bx+4}" y="{by+4}" width="{bw-8}" height="{bh-8}"/></clipPath></defs>']
    win, top = window(0, 0, W, H, "Houssein Setup", "Step 3 of 4")
    s.append(win)
    s.append(page_header(top, "Installing", "Please wait while Setup copies Houssein's skills to your computer."))
    py = by - 28
    s.append(f'<g class="done">{text(22, py + 14, "Installation complete. 0 errors, 2 warnings (both were jokes).", 14, "bold")}'
             f'{text(W - 22, by + 21, "100%", 16, "bold", DARK, "end")}</g>')
    for i, f in enumerate(files):
        s.append(f'<g class="f" style="animation-delay:{i*STEP - period:.2f}s">'
                 f'<rect x="20" y="{py-4}" width="600" height="24" fill="{FACE}"/>{text(22, py + 14, "Copying " + f, 14, "bold")}</g>')
    s.append(sunken(bx, by, bw, bh))
    cell = (bw - 8) / BLOCKS
    for i in range(BLOCKS):
        s.append(f'<rect x="{bx+5+i*cell:.1f}" y="{by+5}" width="{cell-2:.1f}" height="{bh-10}" fill="{NAVY}" shape-rendering="crispEdges"/>')
    s.append(f'<g clip-path="url(#bar)"><rect class="cover" x="{bx+4}" y="{by+4}" width="{bw-8}" height="{bh-8}" fill="{HI}"/></g>')
    ly = by + bh + 18
    lh = 50 + rows * ROW
    s.append(sunken(20, ly, W - 40, lh))
    colw = (W - 40 - 16) / len(SKILLS)
    k = 0
    for gi, (group, items) in enumerate(SKILLS):
        x = round(34 + gi * colw)
        s.append(folder_icon(x, ly + 14))
        s.append(text(x + 26, ly + 30, group, 15, "bold"))
        for ri, (key, name) in enumerate(items):
            y = ly + 46 + ri * ROW
            s.append(f'<svg x="{x+4}" y="{y}" width="20" height="20" viewBox="0 0 256 256">{load_icon(key, f"i{k}_")}</svg>')
            s.append(text(x + 32, y + 15, name, 14))
            k += 1
    gy = ly + lh + 16
    s.append(text(22, gy + 22, "Bored while it installs? Whack.exe ships with the full version.", 13, "normal", INK2))
    s.append(button(W - 22 - 92, gy + 4, 92, "Next >", default=True))
    s.append(button(W - 22 - 92 - 10 - 92, gy + 4, 92, "< Back"))
    s.append('</svg>')
    return "".join(s)


# ---------- 4. Setup Log message box (contributions figure) ----------
def message_box(level):
    H, BW = 156, 540
    x0 = 0
    s = [svg_open(BW, H)]
    win, top = window(x0, 0, BW, H, "Setup Log")
    s.append(win)
    ix, iy = x0 + 24, top + 18
    s.append(f'<circle cx="{ix+20}" cy="{iy+20}" r="19" fill="{HI}" stroke="{DARK}" stroke-width="2"/>'
             f'<rect x="{ix+17}" y="{iy+17}" width="6" height="14" fill="{NAVY}"/>'
             f'<rect x="{ix+17}" y="{iy+8}" width="6" height="6" fill="{NAVY}"/>')
    s.append(text(ix + 60, top + 36, f"Setup found {level} contributions this year.", 16, "bold"))
    s.append(text(ix + 60, top + 58, "No files were harmed. Some were refactored.", 14))
    s.append(button(x0 + BW // 2 - 46, H - 48, 92, "OK", default=True))
    s.append('</svg>')
    return "".join(s)


# ---------- 5. Finish dialog ----------
def finish():
    H = 286
    s = [svg_open(W, H)]
    win, top = window(0, 0, W, H, "Houssein Setup", "Step 4 of 4")
    s.append(win)
    s.append(banner_column(6, top + 4, H - 6 - top - 4))
    cx = 6 + 96 + 26
    s.append(text(cx, top + 50, "Completing the Houssein Setup Wizard", 28, "900"))
    lines = ["Setup has finished installing Houssein Elyatim.",
             "He is now fully installed in your browser.",
             "",
             "To launch Houssein, say hello. He answers faster than this installer."]
    for i, line in enumerate(lines):
        s.append(text(cx, top + 92 + i * 24, line, 16))
    s.append(groove(cx, top + 196, W - 22 - cx))
    s.append(text(cx, top + 228, "The launch buttons are just below this window. They are real links.", 13, "normal", INK2))
    s.append('</svg>')
    return "".join(s)


# ---------- 6. launch buttons (each one is its own linked image) ----------
def launch_button(kind, label, small):
    w, h = 252, 64
    s = [svg_open(w, h), raised(0, 0, w, h)]
    x, y = 16, 18
    if kind == "mail":
        s.append(f'<rect x="{x}" y="{y+3}" width="28" height="22" fill="{HI}" stroke="{DARK}" stroke-width="2"/>'
                 f'<path d="M{x} {y+3}l14 12 14-12" fill="none" stroke="{DARK}" stroke-width="2"/>')
    elif kind == "linkedin":
        s.append(f'<rect x="{x}" y="{y}" width="28" height="28" fill="{NAVY}"/>'
                 + text(x + 14, y + 22, "in", 19, "bold", HI, "middle"))
    elif kind == "website":
        cx, cy = x + 14, y + 14
        s.append(f'<circle cx="{cx}" cy="{cy}" r="13" fill="#008080" stroke="{DARK}" stroke-width="2"/>'
                 f'<ellipse cx="{cx}" cy="{cy}" rx="6" ry="13" fill="none" stroke="{HI}" stroke-width="1.5"/>'
                 f'<path d="M{cx-13} {cy}h26M{cx-11} {cy-7}h22M{cx-11} {cy+7}h22" stroke="{HI}" stroke-width="1.5"/>')
    else:
        s.append(f'<svg x="{x}" y="{y}" width="28" height="28" viewBox="0 0 256 256">{load_icon("github", "gh_")}</svg>')
    s.append(text(x + 42, 29, label, 16, "bold"))
    s.append(text(x + 42, 48, small, 13, "normal", INK2))
    s.append('</svg>')
    return "".join(s)


# ---------- 7. taskbar footer ----------
def taskbar():
    H = 48
    s = [svg_open(W, H), f'<rect width="{W}" height="{H}" fill="{FACE}"/>',
         f'<rect width="{W}" height="2" fill="{LIGHT}"/><rect y="2" width="{W}" height="2" fill="{HI}"/>']
    s.append(raised(4, 8, 104, 34))
    s.append(image(12, 11, 28, 28, FAVICON))
    s.append(text(46, 31, "Start", 17, "bold"))
    s.append(f'<rect x="116" y="8" width="2" height="34" fill="{SHADOW}"/><rect x="118" y="8" width="2" height="34" fill="{HI}"/>')
    s.append(sunken(128, 8, 230, 34, 2, "#e8e8e8"))  # the active task is pressed in
    s.append(image(136, 14, 22, 22, FAVICON))
    s.append(text(166, 31, "Houssein Setup", 15, "bold"))
    s.append(sunken(W - 170, 8, 166, 34, 1, FACE))
    s.append(text(W - 87, 30, "coffee o'clock", 15, "bold", DARK, "middle"))
    s.append('</svg>')
    return "".join(s)


level = int(os.environ.get("LEVEL", "677"))  # contributions figure, as already published
files = {
    "header.svg": header(),
    "step-license.svg": step_header("Step 1 of 4", "License Agreement",
                                    "Please read the following license agreement. Scrolling counts as reading."),
    "step-components.svg": step_header("Step 2 of 4", "Select Components",
                                       "Select the components you want to install. All of them are recommended."),
    "installing.svg": installing(),
    "setup-log.svg": message_box(level),
    "finish.svg": finish(),
    "btn-email.svg": launch_button("mail", "Email", "houssein.elyatim@ensi-uma.tn"),
    "btn-linkedin.svg": launch_button("linkedin", "LinkedIn", "houssein-elyatim"),
    "btn-github.svg": launch_button("github", "GitHub", "housseinelyatim-exe"),
    "btn-website.svg": launch_button("website", "Website", "houssein.app"),
    "taskbar.svg": taskbar(),
}
for name, data in files.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(data)
    print(f"{name:22} {len(data):>7} bytes")

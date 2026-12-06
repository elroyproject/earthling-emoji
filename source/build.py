"""
THE EARTHLING: every expression, built from one body
=====================================================
Run from the top of the repository:

    python3 source/build.py

It writes:
    svg/earthling-<name>.svg          one vector file per expression
    png/<size>/earthling-<name>.png   72, 512 and 1024 pixels square
    preview.svg, preview.png          every expression on one sheet
    faces.js                          the list of expressions, for the
                                      landing page (index.html)
    colors.css                        the Earthling's colors, for the
                                      landing page
    packs/earthling-emoji-slack.zip   every face at 128 pixels, named for
    packs/earthling-emoji-discord.zip Slack (earthling-smile) and Discord
                                      (earthling_smile), with how to add them
    packs/earthling-emoji-whole-set.zip
                                      the artwork only: every SVG and PNG,
                                      and the preview sheet

The body (antennae, head, face) is written once, below. Each expression
adds only what's different: its eyes, its mouth, and anything extra (a
tear, a hand, confetti). To add an expression, add one entry to
EXPRESSIONS. To change the Earthling's look, change BODY or COLORS, and
every expression follows.

PNGs need rsvg-convert (librsvg): `brew install librsvg` on a Mac, or
`apt install librsvg2-bin` on Linux. Without it, only the SVGs are
written. If Pillow is installed (`pip install pillow`), the PNGs are
also compressed, with no change to a single pixel.

The drawing is 250 x 250 units, the size of the original artwork. Smile
and Frown are the original Earthling, redrawn as plain vector shapes.
"""

import io
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZES = (72, 512, 1024)
PACK_SIZE = 128      # the size Slack and Discord show custom emoji best at

# ---------------------------------------------------------------- colors

COLORS = {
    "green": "#5a9129",   # head, antennae, hands
    "dark": "#456f20",    # the face's rim, hand outlines
    "face": "#74c1df",    # the face
    "ink": "#000000",     # eyes, mouths, brows
    "white": "#ffffff",
    "heart": "#e5484d",
    "tear": "#1f6fb2",
    # Confetti: the six Climate Colors.
    "confetti": ["#EB0333", "#E98B21", "#FCCD01", "#46760F", "#196BB7", "#231566"],
}
C = COLORS

# ------------------------------------------------------------------ body

# Straight from the original artwork, minus its duplicate outlines and
# empty clipping groups. The antenna balls sit on top of the head.
BODY = f"""<g fill="{C['green']}">
  <polygon stroke="{C['green']}" points="187.28,51.51 181.51,48.42 159.41,89.77 165.18,92.85"/>
  <polygon stroke="{C['green']}" points="65.36,49.65 70.73,46.78 91.1,84.87 85.72,87.75"/>
  <path stroke="{C['green']}" stroke-width="6" d="M37.24,139.3c1.67-25.68,39.34-74.11,87.87-74.11s87.87,33.18,87.87,74.11-49.38,79.97-97.91,79.97-79.5-54.29-77.83-79.97Z"/>
  <path stroke="{C['green']}" stroke-width="6" d="M53.83,48.89c.67-4.54,6.45-14.42,14.42-14.42s14.42,6.46,14.42,14.42-10.46,12.82-18.42,12.82-11.08-8.28-10.41-12.82Z"/>
  <path stroke="{C['green']}" stroke-width="6" d="M171.7,45.28c0-4.74,6.45-14.41,14.4-14.41s14.4,6.45,14.4,14.41-6.45,14.03-14.4,14.03-14.4-9.29-14.4-14.03Z"/>
</g>
<path fill="{C['face']}" stroke="{C['dark']}" stroke-width="6" d="M65.74,154.83c0-22.67,25.84-41.04,57.72-41.04s57.72,18.37,57.72,41.04-25.84,41.04-57.72,41.04-57.72-18.37-57.72-41.04Z"/>"""

# ------------------------------------------------------------- features

# One set of measurements for every face, so the whole set matches:
# every eye sits in the same place and takes the same space, every mouth
# uses the same line and stays within the original smile's width, and
# every line has round ends and round corners.

LX, RX, EY = 111.9, 132.6, 143.2   # eye centers, from the original artwork
EYE_W = 11                          # an eye's width; closed eyes and hearts match it
MOUTH = 6.3                         # the mouth line, as in the original
FINE = 4.5                          # closed eyes, brows, and Zs

# The original open eyes: two tall ovals.
LEFT_EYE = '<path d="M112.84,134.17c1.78.58,4.92,4.84,4.16,9.75s-3.87,8.49-6.93,8.01-4.51-6.6-3.75-11.5c.77-4.9,4.74-6.84,6.52-6.26Z"/>'
RIGHT_EYE = '<path d="M132.83,152.07c1.84-.05,5.27-4.03,5.27-9s-2.36-9-5.27-9-6.01,2.32-5.76,9.27c.25,6.95,3.92,8.77,5.76,8.73Z"/>'


def ink(shapes):
    return f'<g fill="{C["ink"]}">{shapes}</g>'


def eyes():
    return ink(LEFT_EYE + RIGHT_EYE)


def line(d, width=MOUTH, color=None):
    """A stroked line with round ends and round corners."""
    return (f'<path d="{d}" fill="none" stroke="{color or C["ink"]}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def happy_eye(x, y=EY):
    """A closed, smiling eye, as wide as an open one: an upside-down U."""
    h = EYE_W / 2
    return line(f"M{x - h},{y + 3} Q{x},{y - 7} {x + h},{y + 3}", FINE)


def shut_eye(x, y=EY):
    """A closed, resting eye, as wide as an open one: a U."""
    h = EYE_W / 2
    return line(f"M{x - h},{y - 2} Q{x},{y + 7} {x + h},{y - 2}", FINE)


def brows(left, right):
    """Two eyebrows, each from (x1, y1) to (x2, y2). They sit low enough
    to leave clear space below the rim of the face."""
    return "".join(line(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", FINE) for a, b in (left, right))


def heart(x, y, s=0.8):
    """A heart centered on (x, y), with soft points. At the default size
    it's as big as an eye."""
    return (f'<path transform="translate({x} {y}) scale({s})" fill="{C["heart"]}" stroke="{C["heart"]}" '
            'stroke-width="2.5" stroke-linejoin="round" '
            'd="M0,9 C-4,5.5 -10,1.8 -10,-3.2 C-10,-7.2 -6.8,-9.5 -4.1,-9.5 C-2,-9.5 -0.6,-8.3 0,-6.9 '
            'C0.6,-8.3 2,-9.5 4.1,-9.5 C6.8,-9.5 10,-7.2 10,-3.2 C10,1.8 4,5.5 0,9 Z"/>')


def tear(x, y, s=0.85):
    """A tear drop with a soft tip."""
    return (f'<path transform="translate({x} {y}) scale({s})" fill="{C["tear"]}" stroke="{C["white"]}" '
            'stroke-width="1.6" stroke-linejoin="round" '
            'd="M0,-8.5 C1.2,-6.5 6,-1.5 6,3 C6,6.6 3.3,9 0,9 C-3.3,9 -6,6.6 -6,3 C-6,-1.5 -1.2,-6.5 0,-8.5 Z"/>')


# Mouths. Smile and Frown are the originals, traced into vector lines;
# every other mouth keeps to their width and line.
SMILE = line("M88.4,161.6 C106.6,183.3 138.3,176.0 157.9,161.6")
FROWN = line("M96.3,164.9 C115.0,159.0 135.0,166.0 151.8,173.6")
CONTENT = line("M97,166 Q124,177 151,166")                       # sleepy: a soft, small smile
WAVY = line("M97,170 Q106,162 115,170 Q124,178 133,170 Q142,162 151,170")
HMM = line("M98,171 Q124,170 150,164")                           # thinking: a straight, tilted mouth


def open_smile():
    """A wide, open smile with soft corners, as wide as the original."""
    shape = ("M95,159.5 C108,161.5 139,161.5 152,159.5 C157.5,158.8 160,163 157.4,168.4 "
             "C151,181 138,187.5 123.5,187.5 C109,187.5 96,181 89.6,168.4 C87,163 89.5,158.8 95,159.5 Z")
    return (f'<clipPath id="mouth"><path d="{shape}"/></clipPath>'
            f'<path d="{shape}" fill="#2b1d1d"/>'
            f'<ellipse cx="123.5" cy="187" rx="15" ry="8" fill="#e06b6b" clip-path="url(#mouth)"/>'
            f'<path d="{shape}" fill="none" stroke="{C["ink"]}" stroke-width="{FINE}" stroke-linejoin="round"/>')


# The thinking hand: a fist with the pointer finger raised to the chin.
# The thumb lies across the front of the fist, so the raised digit reads
# as a finger. The fist and finger are one shape with one outline; the
# thumb has its own outline on top.

OUTLINE = 7     # twice the visible outline width


def silhouette(shapes, details=""):
    """Shapes merged into one green form with one dark outline."""
    return (f'<g fill="{C["dark"]}" stroke="{C["dark"]}" stroke-width="{OUTLINE}" stroke-linejoin="round">{shapes}</g>'
            f'<g fill="{C["green"]}">{shapes}</g>'
            f'<g fill="none" stroke="{C["dark"]}" stroke-width="2.6" stroke-linecap="round">{details}</g>')


def thinking_hand(x, y, angle=0, s=1.0):
    fist_and_finger = ('<rect x="-15" y="-11" width="30" height="26" rx="11"/>'
                       '<rect x="3.5" y="-32" width="8.5" height="27" rx="4.25"/>')
    thumb = '<rect x="-14" y="2" width="22" height="10" rx="5"/>'
    return (f'<g transform="translate({x} {y}) rotate({angle}) scale({s})">'
            f'{silhouette(fist_and_finger)}{silhouette(thumb)}</g>')


FINGERS = ((-9, -20), (-3, -7), (3, 7), (9, 20))     # each finger's base x and tilt


def open_hand(x, y, angle=0, s=1.0, thumb=-1, arm=0, outline=True, part="all", closed=False):
    """An open hand, fingers spread and up, with the thumb on the left
    (thumb=-1) or the right (thumb=1). With arm > 0, a forearm of that
    length runs down from the wrist. Outlined, the hand and arm are one
    shape with one outline, for hands in front of the face; plain, they
    are flat green like the antennae, for arms reaching out from behind
    the head. part="hand" leaves the thumb off and part="thumb" draws only
    the thumb, so the thumb can wrap over something the hand holds.
    closed=True keeps the fingers together, for a gentle hold, with fine
    lines between them."""
    palm = '<rect x="-13" y="-6" width="26" height="22" rx="10"/>'
    if closed:
        fingers = "".join(f'<rect x="{fx - 3.6}" y="-21" width="7.2" height="24" rx="3.6"/>'
                          for fx in (-9.5, -3.2, 3.2, 9.5))
        gaps = '<path d="' + "".join(f"M{gx},-16 L{gx},-6" for gx in (-6.3, 0, 6.3)) + '"/>'
    else:
        fingers = "".join(f'<rect x="{fx - 3.8}" y="-25" width="7.6" height="26" rx="3.8" transform="rotate({a} {fx} 2)"/>'
                          for fx, a in FINGERS)
        gaps = ""
    thumb_shape = (f'<rect x="-3.8" y="-18" width="7.6" height="21" rx="3.8" '
                   f'transform="translate({11 * thumb} 8) rotate({(30 if closed else 62) * thumb})"/>')
    forearm = f'<rect x="-8" y="8" width="16" height="{arm}" rx="8"/>' if arm else ""
    shapes = {"all": forearm + palm + fingers + thumb_shape,
              "hand": forearm + palm + fingers,
              "thumb": thumb_shape}[part]
    body = silhouette(shapes, gaps if part != "thumb" else "") if outline else f'<g fill="{C["green"]}">{shapes}</g>'
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({s})">{body}</g>'


def cheering_arms():
    """Both arms up in a cheer, flat green like the antennae, reaching out
    from behind the head."""
    return (open_hand(30, 92, -24, 1.05, 1, 70, outline=False) +
            open_hand(220, 92, 24, 1.05, -1, 70, outline=False))


def zzz():
    """Three Zs drifting up, for sleepy: the face's blue with the rim's
    dark green around it, so they show on light and dark backgrounds."""
    out = []
    for x, y, s in ((205, 97, 1.1), (222, 70, 0.88), (235, 49, 0.68)):
        w = 16 * s
        d = f"M{x},{y} L{x + w},{y} L{x},{y + w} L{x + w},{y + w}"
        out.append(line(d, (FINE + 3.4) * s, C["dark"]) + line(d, FINE * s, C["face"]))
    return "".join(out)


def confetti():
    """Soft pieces of confetti in the six Climate Colors."""
    bits = [(44, 236, 20), (16, 150, -30), (40, 30, 45), (188, 92, -20), (236, 150, 35),
            (210, 30, -45), (118, 22, 15), (150, 30, -40), (95, 34, 60), (128, 52, 10),
            (14, 52, -15), (238, 200, 30), (14, 200, -30)]
    out = []
    for i, (x, y, a) in enumerate(bits):
        color = C["confetti"][i % 6]
        if i % 3 == 2:
            out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
        else:
            out.append(f'<rect x="{x - 3}" y="{y - 7}" width="6" height="14" rx="3" fill="{color}" transform="rotate({a} {x} {y})"/>')
    return "".join(out)


def steam(x, y, flip=1):
    """A puff of steam, for frustrated."""
    circles = [(0, 0, 9), (11 * flip, -8, 8), (20 * flip, 3, 7), (8 * flip, 7, 7)]
    shapes = "".join(f'<circle cx="{x + cx}" cy="{y + cy}" r="{r}"/>' for cx, cy, r in circles)
    return (f'<g fill="#c9d6dc" stroke="#8fa3ad" stroke-width="5">{shapes}</g>'
            f'<g fill="#e3ebee">{shapes}</g>')


def big_eyes(k=1.18):
    """The open eyes, a little wider, for shocked."""
    return ink(f'<g transform="translate({LX} {EY}) scale({k}) translate({-LX} {-EY})">{LEFT_EYE}</g>'
               f'<g transform="translate({RX} {EY}) scale({k}) translate({-RX} {-EY})">{RIGHT_EYE}</g>')


def blush():
    """Soft pink cheeks."""
    return "".join(f'<ellipse cx="{x}" cy="157" rx="7" ry="4" fill="#f29ca3" opacity="0.8"/>' for x in (94, 153))


def arched_brows(lift=0):
    """Gently raised, curved brows."""
    return (line(f"M104,{130 - lift} Q110,{125 - lift} 116,{127 - lift}", FINE) +
            line(f"M129,{127 - lift} Q135,{125 - lift} 141,{130 - lift}", FINE))


def grimace():
    """A clenched, toothy mouth, within the original smile's width."""
    return (f'<rect x="101" y="161" width="45" height="15" rx="6" fill="{C["white"]}" '
            f'stroke="{C["ink"]}" stroke-width="{FINE}" stroke-linejoin="round"/>' +
            line("M103,168.5 L144,168.5", 2.6) +
            "".join(line(f"M{x},162.5 L{x},174.5", 2.6) for x in (112, 123.5, 135)))


def open_o():
    """A round, open mouth, for shocked."""
    return (f'<ellipse cx="123.5" cy="172" rx="8.5" ry="10.5" fill="#2b1d1d" '
            f'stroke="{C["ink"]}" stroke-width="{FINE}"/>')


# ----------------------------------------------------------- expressions

# Each expression: (what it is, what's drawn behind the body, what's
# drawn on top of the face). Order here is the order on the preview sheet.
SAD_BROWS = ((104, 130), (115, 126.5)), ((129.5, 126.5), (140.5, 130))
CROSS_BROWS = ((104, 127.8), (114.5, 132)), ((130, 132), (140.5, 127.8))      # lower and steeper
SOFT = line("M98,165 Q124,180 150,165")                          # grateful: a gentle smile

EXPRESSIONS = {
    "smile": ("Smiling", "", eyes() + SMILE),
    "frown": ("Frowning", "", eyes() + FROWN),
    "heart-eyes": ("Heart eyes", "", heart(LX, EY) + heart(RX, EY) + SMILE),
    "wink": ("Winking", "", ink(LEFT_EYE) + happy_eye(RX) + SMILE),
    "crying": ("Crying", "", eyes() + brows(*SAD_BROWS) + FROWN + tear(LX - 12, 153) + tear(RX + 10, 156)),
    "worried": ("Worried", "", eyes() + brows(*SAD_BROWS) + WAVY),
    "sleepy": ("Sleepy", "", shut_eye(LX) + shut_eye(RX) + CONTENT + zzz()),
    "thinking": ("Thinking", "", eyes() + brows(((104, 129), (115, 129)), ((129.5, 127), (140.5, 125.5))) +
                 HMM + thinking_hand(170, 212, -30, 1.25)),
    "celebrating": ("Celebrating", confetti() + cheering_arms(), happy_eye(LX) + happy_eye(RX) + open_smile()),
    "frustrated": ("Frustrated", "", eyes() + brows(*CROSS_BROWS) + grimace() +
                   steam(18, 104, 1) + steam(232, 104, -1)),
    "shocked": ("Shocked", "", big_eyes() + arched_brows(2.2) + open_o()),
    "grateful": ("Grateful", "", shut_eye(LX) + shut_eye(RX) + blush() + SOFT +
                 heart(200, 106, 1.4) + heart(225, 76, 0.95)),
}

# ---------------------------------------------------------------- output


def drawing(name, behind, front):
    return f"{behind}\n{BODY}\n{front}"


def svg(name, label, behind, front):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 250" role="img" aria-label="Earthling: {label}">\n'
            f'<title>Earthling: {label}</title>\n{drawing(name, behind, front)}\n</svg>\n')


def preview(names):
    cols = 3
    rows = -(-len(names) // cols)
    cell, label_h = 250, 34
    parts = []
    for i, n in enumerate(names):
        label, behind, front = EXPRESSIONS[n]
        x, y = (i % cols) * cell, (i // cols) * (cell + label_h)
        body = drawing(n, behind, front).replace('id="mouth"', f'id="mouth-{n}"').replace("url(#mouth)", f"url(#mouth-{n})")
        parts.append(f'<g transform="translate({x} {y})">{body}'
                     f'<text x="125" y="{cell + 18}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" '
                     f'font-size="20" fill="#333333">{n}</text></g>')
    w, h = cols * cell, rows * (cell + label_h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>{"".join(parts)}</svg>\n')


def colors_css():
    """The Earthling's colors as page variables, so the landing page never
    retypes them."""
    rows = "\n".join(f"  --ee-{k}: {v};" for k, v in (("green", C["green"]), ("dark", C["dark"]), ("face", C["face"])))
    return ("/* The Earthling's colors, for the landing page. Written by\n"
            "   source/build.py from COLORS: don't edit this file; change build.py\n"
            "   and run it again. */\n\n"
            f":root {{\n{rows}\n}}\n")


def faces_js():
    """The landing page's list of faces and sizes, in sheet order."""
    rows = ",\n".join(f'  {{ name: "{n}", label: "{label}" }}' for n, (label, _, _) in EXPRESSIONS.items())
    return ("/* The Earthling's expressions and PNG sizes, for the landing page.\n"
            "   Written by source/build.py from EXPRESSIONS and SIZES: don't edit\n"
            "   this file; change build.py and run it again. */\n\n"
            f"export const FACES = [\n{rows}\n];\n\n"
            f"export const SIZES = [{', '.join(map(str, SIZES))}];\n")


def main():
    (ROOT / "svg").mkdir(exist_ok=True)
    # Remove files for any expression no longer in EXPRESSIONS, so nothing
    # is left behind.
    keep = {f"earthling-{n}" for n in EXPRESSIONS}
    for f in [*(ROOT / "svg").glob("earthling-*.svg"), *(ROOT / "png").glob("*/earthling-*.png")]:
        if f.stem not in keep:
            f.unlink()
    for name, (label, behind, front) in EXPRESSIONS.items():
        (ROOT / "svg" / f"earthling-{name}.svg").write_text(svg(name, label, behind, front), newline="\r\n")
    (ROOT / "preview.svg").write_text(preview(list(EXPRESSIONS)), newline="\r\n")
    (ROOT / "faces.js").write_text(faces_js(), newline="\r\n")
    (ROOT / "colors.css").write_text(colors_css(), newline="\r\n")

    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        print("Wrote the SVGs. Install rsvg-convert to write the PNGs too.")
        return
    for size in SIZES:
        (ROOT / "png" / str(size)).mkdir(parents=True, exist_ok=True)
        for name in EXPRESSIONS:
            subprocess.run([rsvg, "-w", str(size), "-h", str(size), str(ROOT / "svg" / f"earthling-{name}.svg"),
                            "-o", str(ROOT / "png" / str(size) / f"earthling-{name}.png")], check=True)
    subprocess.run([rsvg, "-w", "1000", str(ROOT / "preview.svg"), "-o", str(ROOT / "preview.png")], check=True)
    try:
        from PIL import Image
        for f in [*(ROOT / "png").glob("*/*.png"), ROOT / "preview.png"]:
            im = Image.open(f)
            im.load()
            im.save(f, optimize=True)
    except ImportError:
        pass
    write_packs(rsvg)
    write_whole_set()
    print(f"Wrote {len(EXPRESSIONS)} expressions as SVG and PNG ({', '.join(map(str, SIZES))}), "
          f"plus the preview, the Slack and Discord packs, and the whole set.")


# ------------------------------------------------------------ chat packs

# How to add each pack, written into the pack itself. {count} and {first}
# are filled in, so the words follow EXPRESSIONS.
PACKS = {
    "slack": {
        "name": lambda n: f"earthling-{n}",
        "how": """EARTHLING EMOJI FOR SLACK
{count} custom emoji, {size} x {size} pixels, with clear backgrounds.
Public domain (CC0): use them anywhere, no credit needed.

TO ADD THEM
1. In Slack on a computer, click the smiley face in any message box,
   then click Add Emoji.
2. Click Upload Image and choose a file from this folder.
3. Name it the same as the file, without .png: {first}
4. Click Save. Repeat for each face.

Then type :earthling- in any message to see them all.

TIP: Slack lets one emoji have more than one name. To make
:earthling-angry: work too, open Customize Workspace, click Add Alias,
and point it at earthling-frustrated.

More faces, sizes, and the vector files: https://earthlingemoji.com
""",
    },
    "discord": {
        "name": lambda n: f"earthling_{n.replace('-', '_')}",
        "how": """EARTHLING EMOJI FOR DISCORD
{count} custom emoji, {size} x {size} pixels, with clear backgrounds.
Public domain (CC0): use them anywhere, no credit needed.

TO ADD THEM (you need permission to manage the server's emoji)
1. Open Server Settings, then Emoji, then click Upload Emoji.
2. Choose a file from this folder. Discord names each emoji after its
   file, like {first}, so there's nothing to type. Repeat for each face.

Then type :earthling_ in any message to see them all.

The set uses {count} of the 50 emoji slots a server has without boosts.

More faces, sizes, and the vector files: https://earthlingemoji.com
""",
    },
}

# A fixed date inside the zips, so rebuilding without changing a face
# gives the same files, and git sees no change.
ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def zip_entry(z, name, data):
    info = zipfile.ZipInfo(name, ZIP_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    z.writestr(info, data)


WHOLE_SET_ABOUT = """EARTHLING EMOJI: THE WHOLE SET
{count} expressions, each as an SVG and as PNGs at {sizes} pixels,
all with clear backgrounds. preview.png shows every face on one sheet.

  svg/    sharp at any size, for print and design
  png/    {size_notes}

Public domain (CC0): use them anywhere, for anything, no credit needed.
Please don't present your own version as the official Earthling Emoji
project; the name belongs to the project.

Chat packs for Slack and Discord, and single faces:
https://earthlingemoji.com
"""

SIZE_NOTES = {72: "72 for chat", 512: "512 for profile pictures", 1024: "1024 for print"}


def write_whole_set():
    """The artwork only, for anyone who wants every face at once."""
    folder = "earthling-emoji"
    about = WHOLE_SET_ABOUT.format(
        count=len(EXPRESSIONS), sizes=", ".join(map(str, SIZES)),
        size_notes=", ".join(SIZE_NOTES.get(s, str(s)) for s in SIZES))
    with zipfile.ZipFile(ROOT / "packs" / "earthling-emoji-whole-set.zip", "w") as z:
        zip_entry(z, f"{folder}/ABOUT.txt", about.replace("\n", "\r\n"))
        zip_entry(z, f"{folder}/preview.png", (ROOT / "preview.png").read_bytes())
        for n in EXPRESSIONS:
            zip_entry(z, f"{folder}/svg/earthling-{n}.svg", (ROOT / "svg" / f"earthling-{n}.svg").read_bytes())
        for size in SIZES:
            for n in EXPRESSIONS:
                zip_entry(z, f"{folder}/png/{size}/earthling-{n}.png",
                          (ROOT / "png" / str(size) / f"earthling-{n}.png").read_bytes())


def write_packs(rsvg):
    """One zip per chat app: every face at PACK_SIZE, named the way that
    app expects, plus how to add them."""
    (ROOT / "packs").mkdir(exist_ok=True)
    images = {}
    with tempfile.TemporaryDirectory() as tmp:
        for n in EXPRESSIONS:
            out = Path(tmp) / f"{n}.png"
            subprocess.run([rsvg, "-w", str(PACK_SIZE), "-h", str(PACK_SIZE),
                            str(ROOT / "svg" / f"earthling-{n}.svg"), "-o", str(out)], check=True)
            images[n] = out.read_bytes()
    try:
        from PIL import Image
        for n, data in images.items():
            im = Image.open(io.BytesIO(data))
            im.load()
            buf = io.BytesIO()
            im.save(buf, format="PNG", optimize=True)
            images[n] = buf.getvalue()
    except ImportError:
        pass
    for app, pack in PACKS.items():
        folder = f"earthling-emoji-{app}"
        how = pack["how"].format(count=len(EXPRESSIONS), size=PACK_SIZE,
                                 first=pack["name"](next(iter(EXPRESSIONS))))
        with zipfile.ZipFile(ROOT / "packs" / f"{folder}.zip", "w") as z:
            zip_entry(z, f"{folder}/HOW-TO-ADD.txt", how.replace("\n", "\r\n"))
            for n, data in images.items():
                zip_entry(z, f"{folder}/{pack['name'](n)}.png", data)


if __name__ == "__main__":
    main()

"""
THE EARTHLING: every expression, built from one body
=====================================================
Run from the top of the repository:

    python3 source/build.py

It writes:
    svg/earthling-<name>.svg          one vector file per expression
    png/<size>/earthling-<name>.png   72, 512 and 1024 pixels square
    preview.svg, preview.png          every expression on one sheet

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

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZES = (72, 512, 1024)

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

# Eye centers, from the original artwork.
LX, RX, EY = 111.6, 132.6, 143.1


def eyes():
    """The original eyes: two tall ovals."""
    return (f'<g fill="{C["ink"]}">'
            '<path d="M112.84,134.17c1.78.58,4.92,4.84,4.16,9.75s-3.87,8.49-6.93,8.01-4.51-6.6-3.75-11.5c.77-4.9,4.74-6.84,6.52-6.26Z"/>'
            '<path d="M132.83,152.07c1.84-.05,5.27-4.03,5.27-9s-2.36-9-5.27-9-6.01,2.32-5.76,9.27c.25,6.95,3.92,8.77,5.76,8.73Z"/>'
            '</g>')


def oval_eye(x, y=EY, rx=5.2, ry=9):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{C["ink"]}"/>'


def line(d, width=6.3, color=None):
    """A stroked line with round ends, like the original mouths."""
    return (f'<path d="{d}" fill="none" stroke="{color or C["ink"]}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def happy_eye(x, y=EY + 2):
    """A closed, smiling eye: an upside-down U."""
    return line(f"M{x - 6.5},{y + 3} Q{x},{y - 9} {x + 6.5},{y + 3}", 4.5)


def shut_eye(x, y=EY + 1):
    """A closed, resting eye: a U."""
    return line(f"M{x - 6.5},{y - 2} Q{x},{y + 7} {x + 6.5},{y - 2}", 4.5)


def brows(left, right, width=4):
    """Two eyebrows, each a pair of points ((x1, y1), (x2, y2))."""
    return "".join(line(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", width) for a, b in (left, right))


def heart(x, y, s=1.0):
    """A heart centered on (x, y)."""
    return (f'<path transform="translate({x} {y}) scale({s})" fill="{C["heart"]}" '
            'd="M0,10 C-4,6 -11,2 -11,-3.5 C-11,-8 -7.5,-10.5 -4.5,-10.5 C-2.2,-10.5 -0.7,-9.2 0,-7.6 '
            'C0.7,-9.2 2.2,-10.5 4.5,-10.5 C7.5,-10.5 11,-8 11,-3.5 C11,2 4,6 0,10 Z"/>')


def tear(x, y, s=1.0):
    """A tear drop, its tip at the top."""
    return (f'<path transform="translate({x} {y}) scale({s})" fill="{C["tear"]}" '
            f'stroke="{C["white"]}" stroke-width="1.5" '
            'd="M0,-9 C2.5,-4.5 6,-1 6,3 C6,6.6 3.3,9 0,9 C-3.3,9 -6,6.6 -6,3 C-6,-1 -2.5,-4.5 0,-9 Z"/>')


# The original mouths, traced into vector lines.
SMILE = line("M88.4,161.6 C106.6,183.3 138.3,176.0 157.9,161.6")
FROWN = line("M96.3,164.9 C115.0,159.0 135.0,166.0 151.8,173.6")


def open_mouth(top=160, bottom=185, left=92, right=155):
    """A wide, open smile with a row of teeth."""
    mid = (left + right) / 2
    shape = f"M{left},{top} Q{mid},{top - 2} {right},{top} Q{right - 2},{bottom + 2} {mid},{bottom} Q{left + 2},{bottom + 2} {left},{top} Z"
    return (f'<clipPath id="mouth"><path d="{shape}"/></clipPath>'
            f'<path d="{shape}" fill="#2b1d1d"/>'
            f'<rect x="{left}" y="{top - 3}" width="{right - left}" height="8" fill="{C["white"]}" clip-path="url(#mouth)"/>'
            f'<ellipse cx="{mid}" cy="{bottom - 1}" rx="{(right - left) * 0.2}" ry="5" fill="#e06b6b" clip-path="url(#mouth)"/>'
            f'<path d="{shape}" fill="none" stroke="{C["ink"]}" stroke-width="4" stroke-linejoin="round"/>')


# Hands. Each hand is a few simple shapes (a palm, fingers, a thumb)
# merged into one silhouette: the outline is drawn first, thick and dark,
# then the green on top, so the pieces join without seams. A few thin
# lines add the finger details.

OUTLINE = 7     # twice the visible outline width


def silhouette(shapes, details="", transform=""):
    """Shapes merged into one green form with one dark outline."""
    t = f' transform="{transform}"' if transform else ""
    return (f'<g{t}>'
            f'<g fill="{C["dark"]}" stroke="{C["dark"]}" stroke-width="{OUTLINE}" stroke-linejoin="round">{shapes}</g>'
            f'<g fill="{C["green"]}">{shapes}</g>'
            f'<g fill="none" stroke="{C["dark"]}" stroke-width="2.6" stroke-linecap="round">{details}</g>'
            '</g>')


def place(x, y, angle=0, s=1.0, flip=False):
    return f"translate({x} {y}) rotate({angle}) scale({-s if flip else s} {s})"


def finger(x, y, angle, length, width=8):
    """A rounded finger rising from (x, y) at an angle (0 = straight up)."""
    return (f'<rect x="{-width / 2}" y="{-length}" width="{width}" height="{length + width}" rx="{width / 2}" '
            f'transform="translate({x} {y}) rotate({angle})"/>')


def thumbs_up_hand(x, y, angle=0, s=1.0):
    """A fist, knuckles facing out, with the thumb up."""
    shapes = ('<rect x="-17" y="-9" width="34" height="30" rx="10"/>' +
              finger(-6, -4, -6, 24, 12))
    # The curled fingers across the front of the fist.
    details = "M-1,1 Q8,-1 15,1 M-1,8.5 Q8,6.5 15,8.5 M-1,16 Q8,14 15,16"
    return silhouette(shapes, f'<path d="{details}"/>', place(x, y, angle, s))


def open_hand(x, y, angle=0, s=1.0, flip=False, arm=0):
    """An open hand, fingers spread: for waving and cheering. `flip`
    mirrors it, for a left hand. `arm` adds a forearm of that length,
    part of the same shape, so the wrist has no seam."""
    shapes = ((f'<rect x="-7" y="8" width="14" height="{arm}" rx="7"/>' if arm else "") +'<rect x="-14" y="-10" width="28" height="27" rx="11"/>' +
              finger(-8.5, -4, -17, 19) + finger(-2.8, -6, -6, 23) +
              finger(3, -6, 5, 22) + finger(8.6, -4, 16, 18) +
              finger(-11, 9, -62, 15, 9))
    return silhouette(shapes, "", place(x, y, angle, s, flip))


def chin_hand(x, y, angle=0, s=1.0):
    """A loose fist with the pointer finger raised to the chin."""
    shapes = ('<rect x="-15" y="-9" width="30" height="26" rx="10"/>' +
              finger(-7, -4, -4, 22))
    details = "M-1,0 Q7,-1.5 13,0 M-1,7 Q7,5.5 13,7 M-13,10 Q-6,8 0,11"
    return silhouette(shapes, f'<path d="{details}"/>', place(x, y, angle, s))


def zzz():
    """Three Zs drifting up, for sleepy."""
    out = []
    for x, y, s in ((206, 98, 1.0), (222, 72, 0.8), (234, 52, 0.62)):
        w, h = 16 * s, 16 * s
        out.append(line(f"M{x},{y} L{x + w},{y} L{x},{y + h} L{x + w},{y + h}", 4.5 * s, C["dark"]))
    return "".join(out)


def confetti():
    """Small pieces of confetti in the six Climate Colors."""
    bits = [(30, 70, 20), (40, 108, -30), (24, 150, 45), (214, 78, -20), (226, 118, 35),
            (210, 165, -45), (118, 22, 15), (150, 30, -40), (95, 34, 60), (226, 30, 10),
            (20, 36, -15), (232, 200, 30), (22, 198, -30)]
    out = []
    for i, (x, y, a) in enumerate(bits):
        color = C["confetti"][i % 6]
        if i % 3 == 2:
            out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
        else:
            out.append(f'<rect x="{x - 3}" y="{y - 7}" width="6" height="14" rx="1.5" fill="{color}" transform="rotate({a} {x} {y})"/>')
    return "".join(out)


def motion(x, y):
    """Two short lines beside a waving hand."""
    return (line(f"M{x},{y} Q{x + 5},{y - 9} {x + 2},{y - 18}", 3.5, C["dark"]) +
            line(f"M{x + 9},{y + 4} Q{x + 15},{y - 7} {x + 12},{y - 19}", 3.5, C["dark"]))


# ----------------------------------------------------------- expressions

# Each expression: (what it is, what's drawn behind the body, what's
# drawn on top of the face). Order here is the order on the preview sheet.
EXPRESSIONS = {
    "smile": ("Smiling", "", eyes() + SMILE),
    "frown": ("Frowning", "", eyes() + FROWN),

    # The happy set
    "grin": ("A big grin", "", eyes() + open_mouth()),
    "laughing": ("Laughing", "", happy_eye(LX) + happy_eye(RX) + open_mouth(top=158, bottom=188) +
                 tear(84, 150, 0.7) + tear(163, 150, 0.7)),
    "heart-eyes": ("Heart eyes", "", heart(LX - 2, EY, 0.78) + heart(RX + 3, EY, 0.78) + SMILE),
    "wink": ("Winking", "", oval_eye(LX) + happy_eye(RX + 1, EY + 1) +
             line("M92,164 C110,182 138,176 156,158")),

    # The feelings set
    "crying": ("Crying", "", eyes() + brows(((103, 128), (115, 124)), ((128, 124), (140, 128))) +
               FROWN + tear(LX - 11, 161, 1.0) + tear(RX + 12, 161, 1.0)),
    "worried": ("Worried", "", eyes() + brows(((102, 129), (116, 122)), ((128, 122), (142, 129))) +
                line("M100,172 Q107,165 114,171 Q121,177 128,170 Q135,164 145,171", 5)),
    "surprised": ("Surprised", "", oval_eye(LX, EY - 2, 6.2, 11) + oval_eye(RX, EY - 2, 6.2, 11) +
                  brows(((103, 123), (116, 120)), ((128, 120), (141, 123))) +
                  f'<ellipse cx="122" cy="174" rx="8" ry="10" fill="#2b1d1d" stroke="{C["ink"]}" stroke-width="4"/>'),
    "sleepy": ("Sleepy", "", shut_eye(LX) + shut_eye(RX) + line("M114,172 Q122,175 130,172", 4.5) + zzz()),

    # The action set
    "thumbs-up": ("Thumbs up", "", eyes() + SMILE + thumbs_up_hand(198, 190, 0, 1.3)),
    "waving": ("Waving", open_hand(224, 94, 18, 1.15, arm=46), eyes() + SMILE + motion(234, 58)),
    "celebrating": ("Celebrating", confetti() + open_hand(31, 86, -20, 1.2, flip=True, arm=48) +
                    open_hand(219, 86, 20, 1.2, arm=48),
                    happy_eye(LX) + happy_eye(RX) + open_mouth()),
    "thinking": ("Thinking", "", oval_eye(LX + 3, EY - 4, 4.6, 8) + oval_eye(RX + 3, EY - 4, 4.6, 8) +
                 brows(((104, 126), (117, 127)), ((127, 121), (140, 124))) +
                 line("M106,174 Q122,170 141,166", 5) + chin_hand(158, 214, -38, 1.15)),
}

# Expressions whose extras reach past the frame shift the whole drawing
# sideways, in drawing units, so nothing is cut off.
SHIFT = {"waving": -16}

# ---------------------------------------------------------------- output


def drawing(name, behind, front):
    body = f"{behind}\n{BODY}\n{front}"
    dx = SHIFT.get(name)
    return f'<g transform="translate({dx} 0)">\n{body}\n</g>' if dx else body


def svg(name, label, behind, front):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 250" role="img" aria-label="Earthling: {label}">\n'
            f'<title>Earthling: {label}</title>\n{drawing(name, behind, front)}\n</svg>\n')


def preview(names):
    cols = 4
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


def main():
    (ROOT / "svg").mkdir(exist_ok=True)
    for name, (label, behind, front) in EXPRESSIONS.items():
        (ROOT / "svg" / f"earthling-{name}.svg").write_text(svg(name, label, behind, front), newline="\r\n")
    (ROOT / "preview.svg").write_text(preview(list(EXPRESSIONS)), newline="\r\n")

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
    print(f"Wrote {len(EXPRESSIONS)} expressions as SVG and PNG ({', '.join(map(str, SIZES))}), plus the preview.")


if __name__ == "__main__":
    main()

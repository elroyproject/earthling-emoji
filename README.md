[![Artwork: CC0 1.0](https://img.shields.io/badge/Artwork-CC0%201.0-lightgrey.svg)](https://creativecommons.org/publicdomain/zero/1.0/)
[![Code: MIT](https://img.shields.io/badge/Code-MIT-lightgrey.svg)](./LICENSE-CODE)

# Earthling Emoji™
A planet-friendly, open-source emoji character for universal use.

![The Earthling in 12 expressions](./preview.png)

Earthlings are champions of nature, always striving to protect and beautify
our home planet. The **Earthling Emoji** gives people a planet-friendly,
open-source avatar and emoji to celebrate our care, our progress, and our
victories. It's in the public domain: use it anywhere, for anything, with
no credit needed.

* **Creator:** Heather Succio
* **Part of:** [Elroy Project](https://elroyproject.com)
* **Website:** [earthlingemoji.com](https://earthlingemoji.com), where anyone
  can choose a face and download it
* **License:** Artwork in the public domain ([CC0 1.0](./LICENSE)); code
  under the [MIT License](./LICENSE-CODE)

---

## The expressions

| | Name | | Name | | Name |
|---|---|---|---|---|---|
| ![](./png/72/earthling-smile.png) | `smile` | ![](./png/72/earthling-frown.png) | `frown` | ![](./png/72/earthling-heart-eyes.png) | `heart-eyes` |
| ![](./png/72/earthling-wink.png) | `wink` | ![](./png/72/earthling-crying.png) | `crying` | ![](./png/72/earthling-worried.png) | `worried` |
| ![](./png/72/earthling-sleepy.png) | `sleepy` | ![](./png/72/earthling-thinking.png) | `thinking` | ![](./png/72/earthling-celebrating.png) | `celebrating` |
| ![](./png/72/earthling-frustrated.png) | `frustrated` | ![](./png/72/earthling-shocked.png) | `shocked` | ![](./png/72/earthling-grateful.png) | `grateful` |

## Download

| Folder | What's in it |
|---|---|
| `svg/` | **Vector files**, one per expression. Sharp at any size, and editable in Illustrator, Figma, Inkscape, or any vector app |
| `png/72/` | Small PNGs, for chat apps and custom emoji |
| `png/512/` | Medium PNGs, for avatars and profile pictures |
| `png/1024/` | Large PNGs, for print and app icons |
| `preview.png` | Every expression on one sheet |
| `packs/` | **Ready-made downloads:** the whole set (every SVG and PNG, artwork only), and chat packs with every face at 128 pixels, named and zipped for Slack (`earthling-smile`) and Discord (`earthling_smile`), with how to add them |

Every file is named `earthling-<name>`, so `earthling-wink.svg` and
`png/512/earthling-wink.png` are the same face. PNGs have a clear
background.

### The whole set and chat packs
[The whole set](./packs/earthling-emoji-whole-set.zip) holds every face
as SVG and PNG, artwork only. For a whole team or community, the
easiest start is a chat pack:
[Slack](./packs/earthling-emoji-slack.zip) or
[Discord](./packs/earthling-emoji-discord.zip). Each zip holds every face,
sized and named the way that app expects, plus a short `HOW-TO-ADD.txt`.
Discord names don't allow hyphens, so its faces use underscores
(`:earthling_smile:`).

---

## License

**The artwork is in the public domain.** Every Earthling drawing in this
repository (`svg/`, `png/`, the preview sheet, `images/`, and the drawing
in `source/`) is dedicated to the public domain under
[CC0 1.0 Universal](./LICENSE). You can copy it, change it, share it, and
use it in anything, including things you sell, without asking and
without giving credit.

**The code is MIT licensed.** `source/build.py` and the website's code
are under the [MIT License](./LICENSE-CODE). If you reuse the code
itself, keep its license notice with it. That's the only condition, and
it never applies to the pictures.

### Credit is welcome, never required
If you'd like to say where the Earthling came from, this line is plenty:

> Earthling Emoji, earthlingemoji.com

### The name
"Earthling Emoji™" is the name of this project. You're welcome to call the
character the Earthling or Earthling Emoji when you share it, use it, or
build on it. The one thing we ask is that you don't present your own
product, pack, or version as *the* official Earthling Emoji project. The
CC0 dedication covers the artwork; it doesn't cover the name.

## Ways to share it
* **Do:** Use it in your apps, games, classes, campaigns, and merch.
* **Do:** Change its colors or expressions, or add new faces.
* **Do:** Put it in sticker packs and custom emoji sets for your
  community. That's how it spreads.

---

## The website

**earthlingemoji.com** is served from this repository by GitHub Pages. It
lets anyone download the whole set or a chat pack, or choose a single
face at any size. It offers the files in `png/` and `svg/`
directly, so it never keeps a copy of its own.

| File | What it holds |
|---|---|
| `index.html` | The landing page |
| `site.js` | Draws the faces and their downloads |
| `site.css` | The page's look, on top of the Elroy Project core's |
| `colors.css` | The Earthling's colors, for the page. **Written by `build.py`**, so the colors are only ever typed there |
| `faces.js` | The list of faces and sizes. **Written by `build.py`**, so adding or removing a face updates the page too |
| `elroy-core.js` | The one place the code names the Elroy Project core's address (the owner, the footer, the shared look) |
| `404.html`, `foot.js` | "Page not found", with the shared footer |
| `images/share.jpg` | The picture shown when the site or this repository is shared |
| `LICENSE`, `LICENSE-CODE` | The artwork's public-domain dedication (CC0), and the code's MIT license |
| `CNAME`, `.nojekyll` | The site's address, and "serve every file as it is" |
| `.github/workflows/check-links.yml`, `.lycheeignore` | The weekly link check (the core's shared one), and the sites this repository skips |

A face can be linked directly: `earthlingemoji.com/?face=wink`. How every
Elroy Project site writes and looks is in the core's VOICE.md.

## Making changes

Every expression is built from one drawing of the Earthling's body, in
`source/build.py`. The body (antennae, head, and face) is written once;
each expression adds only its own eyes, mouth, and extras, from one set of
shared measurements: every eye sits in the same place at the same size,
every mouth uses the same line within the original smile's width, and
every line has round ends and soft corners. Keep new expressions to the
same measurements, so the set stays cohesive.

* **A new expression:** add one entry to `EXPRESSIONS` in
  `source/build.py`. To remove one, delete its entry; the next build
  removes its files too.
* **The Earthling's colors or shape:** change `COLORS` or `BODY`, and every
  expression follows.
* **After any change,** run `python3 source/build.py` from the top of the
  repository. It rewrites every SVG and PNG, the preview sheet, the
  downloads in `packs/`, and the website's list of faces and colors. PNGs
  need `rsvg-convert` (`brew install librsvg` on a Mac); see the top of
  `build.py`.

`source/illustrator/` keeps the original Illustrator files for Smile and
Frown. The SVGs are now the source of truth: Illustrator opens them
directly.

## History

The Earthling began as two expressions, Smile and Frown, drawn in
Illustrator. In November 2026 it was redrawn as plain vector shapes (the
original mouths were small embedded pictures), and seven new expressions
were added: heart eyes, wink, crying, worried, sleepy, thinking, and
celebrating. In December 2026 three more joined, chosen for the feelings
of climate work: frustrated, shocked, and grateful. Celebrating got
cheering arms. The same month the artwork moved from CC BY 4.0 to the
public domain (CC0), so it can travel anywhere without conditions, and
the code got its own MIT license.

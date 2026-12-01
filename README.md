[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

# earthling-emoji
A planet-friendly, open-source emoji character for universal use.

![The Earthling in 9 expressions](./preview.png)

Earthlings are champions of nature, always striving to protect and beautify
our home planet. The **Earthling Emoji** gives people a planet-friendly,
open-source avatar and emoji to celebrate our care, our progress, and our
victories.

* **Creator:** Heather Succio
* **Part of:** [Elroy Project](https://elroyproject.com)
* **Status:** Open source, Creative Commons

---

## The expressions

| | Name | | Name | | Name |
|---|---|---|---|---|---|
| ![](./png/72/earthling-smile.png) | `smile` | ![](./png/72/earthling-frown.png) | `frown` | ![](./png/72/earthling-heart-eyes.png) | `heart-eyes` |
| ![](./png/72/earthling-wink.png) | `wink` | ![](./png/72/earthling-crying.png) | `crying` | ![](./png/72/earthling-worried.png) | `worried` |
| ![](./png/72/earthling-sleepy.png) | `sleepy` | ![](./png/72/earthling-thinking.png) | `thinking` | ![](./png/72/earthling-celebrating.png) | `celebrating` |

## Download

| Folder | What's in it |
|---|---|
| `svg/` | **Vector files**, one per expression. Sharp at any size, and editable in Illustrator, Figma, Inkscape, or any vector app |
| `png/72/` | Small PNGs, for chat apps and custom emoji (Slack, Discord) |
| `png/512/` | Medium PNGs, for avatars and profile pictures |
| `png/1024/` | Large PNGs, for print and app icons |
| `preview.png` | Every expression on one sheet |

Every file is named `earthling-<name>`, so `earthling-wink.svg` and
`png/512/earthling-wink.png` are the same face. PNGs have a clear
background.

---

## Licensing and attribution

This work is licensed under the **Creative Commons Attribution 4.0
International (CC BY 4.0)** license.

### How to credit
You're free to share, remix, and use this character commercially. We simply
ask that you give this credit:

> **"Earthling Emoji" by Heather Succio (Licensed under CC BY 4.0)**

For full license details, see the [LICENSE](./LICENSE) file in this
repository or visit
[CreativeCommons.org](https://creativecommons.org/licenses/by/4.0/).

## Usage guidelines
* **Do:** Use it in your apps, games, and personal projects.
* **Do:** Feel free to change the colors or expressions to fit your needs.
* **Don't:** Claim ownership of the character, or use the "Earthling Emoji"
  name to suggest an official endorsement by Heather Succio.

---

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
  repository. It rewrites every SVG and PNG and the preview sheet. PNGs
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
celebrating.

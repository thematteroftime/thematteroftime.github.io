# Jiedong Zhang · Personal website

[English](https://thematteroftime.github.io/) · [中文](https://thematteroftime.github.io/zh.html)

## Publishing

Edit the two files in `content/{en,zh}.json` together. Keep project, research and experience IDs in the same order. Rebuild with Python 3 from this directory.

```sh
python3 scripts/build.py
```

Commit the generated `index.html`, `zh.html`, and `assets/waves.svg` alongside changes to the sources. GitHub Pages serves the root of `main`. The build fingerprints each language’s CV separately. The approved exports are `assets/Resume-English.pdf` and `assets/Resume-Chinese.pdf`.

The template is in `src/page.html`. The orbital drawing and line illustrations live in `src/orbit.svg` and `scripts/plates.py`. Layout, controls and links between translations are in `assets/folio.css` and `assets/folio.js`. Each project and experience retains a shareable fragment, for example `zh.html#/work/piano`. The site follows the system’s reduced motion setting until the reader changes it. Videos load on demand.

The locally hosted fonts are subsets of [EB Garamond](https://github.com/google/fonts/tree/main/ofl/ebgaramond) and [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc). The license files are in `assets/fonts`. New Chinese characters outside the subset fall back to a system font.

## Figure notes

- Piano. The video pairs two views of the same simulated key with the wrist fixed and the press command lasting 120 ms. The left view uses the index fingertip and the right uses the pad. `content/keystrokes.json` contains rounded simulation peaks in that same order, one trial per condition. The glove and joint tracking work described in the experience section is separate.
- Tactile support. The simulation excerpt compares a rule for repositioning the fingers with a version that also uses a learned correction. One finger loses support in the upper example and two in the lower one. These selected scenes illustrate behavior, including a fall.
- Active vision. The coin clip shows synchronized views collected during a demonstration. The second clip shows offline attention selection.
- SVSDF. The pillar, beam and ramp simulations display the swept volume of the body envelope only. They do not assess foot contacts or hardware execution.
- OpenArm. The platform photograph comes from [Enactic’s OpenArm repository](https://github.com/enactic/openarm/blob/main/website/static/img/hardware/openarm_and_cell.png).
- The plasma figure reproduces two-temperature dynamics in [agentic-md-for-dummies](https://github.com/thematteroftime/agentic-md-for-dummies). The knowledge garden image comes from [lazy-paper](https://github.com/thematteroftime/lazy-paper).
- The portrait, Rokid certificate and trophy, ambassador appointment and photos from the AI Hackathon Tour at Shanghai Jiao Tong University were supplied by the author.

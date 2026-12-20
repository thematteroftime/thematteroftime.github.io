# Jiedong Zhang · Personal website

[English](https://thematteroftime.github.io/) · [中文](https://thematteroftime.github.io/zh.html)

## Publishing

Edit the two files in `content/{en,zh}.json` together. Keep project, research and experience IDs in the same order. Rebuild with Python 3 from this directory.

```sh
python3 scripts/build.py
```

Commit the generated `index.html`, `zh.html`, and `assets/waves.svg` alongside changes to the sources. GitHub Pages serves the root of `main`. The site is a public research portfolio. Keep application documents outside this repository.

The template is in `src/page.html`. The orbital drawing and line illustrations live in `src/orbit.svg` and `scripts/plates.py`. Layout, controls and links between translations are in `assets/folio.css` and `assets/folio.js`. Each project and experience retains a shareable fragment, for example `zh.html#/work/piano`. The site follows the system’s reduced motion setting until the reader changes it. The build embeds the shared styles and controls in the two pages. Videos load on demand. Use the same file name in `assets/video/compact/` for a smaller encode of a video with the same timeline. It plays at viewport widths up to 900 px, while the direct file link always opens the full version. Put smaller copies of photo and poster assets in `assets/preview/` to keep full-size originals available in the detail view or by opening the photo.

The locally hosted fonts are subsets of [EB Garamond](https://github.com/google/fonts/tree/main/ofl/ebgaramond) and [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc). The license files are in `assets/fonts`. New Chinese characters outside the subset fall back to a system font.

## Figure notes

Choose at most three illustrative items per project, including plots and tables. Reuse a section figure on the homepage by giving its section `"preview": true`. A poster and its video are a single item.

- Sharpa Wave. The institute entry pairs a real test rig with a synthetic glove mapping in simulation. The MANUS response curves come from one recorded motion, analyzed on a 13 ms grid.
- Piano. The first clip compares two simulated three-key presses with a synchronized contact map. The second clip and `content/keystrokes.json` come from a separate fixed-wrist sweep, one press per condition.
- Tactile support. The delay clip shows five separate simulated presses. The paired video excerpts are scenes 02 and 03 of W01 Load Reflex v61, frames 224 through 670 at 25 fps. The reflex is rule-based. These are individual trials, including one failure despite reduced tilt.
- SVSDF. The boxes show discrete GO2 poses. The blue sweep uses two slow-motion excerpts of a simulated turn. The orientation chart compares initial and first-pass discrete poses for three separate test scenes. None of these measures leg contact or tracking performance.
- Rokid. The competition clip is a three-device garment review in the AIUI preview with simulated gestures, replayed recognition and manual measurements. The separate Agentcraft sketch in `src/views.svg` illustrates the idea, not implementation footage.
- Active vision. The nut sequence shows offline Qwen and GroundingDINO analysis at 2 Hz. The annotated coin setup and the two-camera demonstration illustrate the task independently of the model output.
- Evo-RL. [Ye et al., Evo-RL, arXiv:2610.13345v4](https://arxiv.org/html/2610.13345v4), licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Figure 4A was cropped to the bolt insertion row, Figure 1 was resized and both were converted to WebP. The chart uses first-round attempt success rates from Figure 6a.
- Plasma. [Directional correlations and temperature dynamics](https://github.com/thematteroftime/agentic-md-for-dummies/tree/fb1d02c2bf17a3fef322b2c1f2c2480e633ac029/docs/images) are independent simulations. The index shows a detail of panel ER4L from Figure 15.
- Flux Hackathon S2. The opening photo is credited to the [Nanjing University alumni report](https://alumni.nju.edu.cn/b3/52/c21685a832338/pagem.htm) and illustrates the event. The AI Hackathon Tour photos are from a separate event at Shanghai Jiao Tong University.

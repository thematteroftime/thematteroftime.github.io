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

- The pending Code Agent topic has its own single-line entry and no project media.
- Sharpa Wave. The five-finger delay comparison uses the first 170 frames of a simulator recording. The institute entry includes a bench photo and a separate camera view of a static spool test.
- Rokid. The current competition entry is a three-device garment review prototype with replayed recognition, simulated gestures and manual measurements in the AIUI preview.
- Piano. The main clip shows two three-key contact simulations with a synchronized map of the index pad. Each chapter reports peak travel over that trial. The second clip and `content/keystrokes.json` come from a separate fixed-wrist sweep at three command durations, one simulated press per condition.
- Tactile support. The short video shows one controller losing one or two supports. The full comparison adds the hand-coded baseline. The two clips illustrate individual cases, and the accompanying text reports the grouped comparison.
- Active vision. The dual-camera nut sequence shows offline Qwen and GroundingDINO processing of recorded footage at 2 Hz. The four coin pairs are separately prepared dataset examples, selected using annotations.
- SVSDF. The green and purple poses show the robot body now and five samples over four seconds. The three blue sweeps represent body geometry. Leg contact and control remain separate questions. The separate orientation chart compares initial and first-pass discrete poses for three December test scenes. It records the relative rotation angle at changed indices alone, without disclosing trajectories.
- Evo-RL. The PiperX chart reports the first-round attempt success rates in [Ye et al., Fig. 6a and Sec. V-D](https://arxiv.org/html/2610.13345v4#S5.SS4).
- The plasma figure reproduces two-temperature dynamics in [agentic-md-for-dummies](https://github.com/thematteroftime/agentic-md-for-dummies).
- The portrait, Rokid certificate and trophy, ambassador appointment and photos from the AI Hackathon Tour at Shanghai Jiao Tong University were supplied by the author.

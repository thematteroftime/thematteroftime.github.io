# Jiedong Zhang · Personal website

[English](https://thematteroftime.github.io/) · [中文](https://thematteroftime.github.io/zh.html)

## Publishing

Edit the two files in `content/{en,zh}.json` together. Keep project, research and experience IDs in the same order. Rebuild with Python 3 from this directory.

```sh
python3 scripts/build.py
```

Commit the generated `index.html`, `zh.html`, and `assets/waves.svg` alongside changes to the sources. GitHub Pages serves the root of `main`. The site is a public research portfolio. Keep application documents outside this repository.

The template is in `src/page.html`. The orbital drawing and line illustrations live in `src/orbit.svg` and `scripts/plates.py`. Layout, controls and links between translations are in `assets/folio.css` and `assets/folio.js`. Each project and experience retains a shareable fragment, for example `zh.html#/work/tactile`. The former piano link opens the tactile feedback project. The site follows the system’s reduced motion setting until the reader changes it. The build embeds the shared styles and controls in the two pages. Videos load on demand. Use the same file name in `assets/video/compact/` for a smaller encode of a video with the same timeline. It plays in the small project index previews and at viewport widths up to 900 px. The direct file link always opens the full version. Put smaller copies of photo and poster assets in `assets/preview/` to keep full-size originals available in the detail view or by opening the photo.

The locally hosted fonts are subsets of [EB Garamond](https://github.com/google/fonts/tree/main/ofl/ebgaramond) and [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc). The license files are in `assets/fonts`. New Chinese characters outside the subset fall back to a system font.

## Updating a project or experience

Use the same ordered `sections` in each language. Start with what happens in the demonstration. Use the next section to explain the method or the measurement. Close with the result, the work still in progress, or the limit of what the reader just saw. Each section can have a heading, text, a figure, or any combination.

```json
{
  "heading": "How do the chains form?",
  "text": "The two views show the same particles at the same instant.",
  "figure": {
    "video": "assets/video/plasma-order.mp4",
    "caption": "Top view at left, front view at right.",
    "brief": "Two synchronized views",
    "steps": [[0, "Initial grid"], [2.4, "Rearrangement"], [6, "Chains form"]]
  }
}
```

- The first figure appears on the project index by default. Mark a different section with `"preview": true` to use that figure instead. The optional `brief` is a shorter caption for the index.
- Store a poster with the same stem in `assets/`, e.g. `assets/plasma-order.webp`. Still images use `image` instead of `video`. Set `original` to link a cropped figure to a full plate. Use `credit` for external attribution.
- Video steps use seconds measured from the beginning of the published clip. Add a third value to each step and a `readout` label to display per-step measurements, as in the Rokid inspection demo.
- Use `related` for links to other project IDs. The build compares the section order, media, preview selection and chapter times across languages and limits each note to three illustrations. Side-by-side photos count individually. A matched-frame plate pairs the same observation before and after processing with identical framing and counts as one figure. A poster and its video count as one.

## Figure notes

- Sharpa Wave. The institute entry pairs a real test rig with a synthetic glove mapping in simulation. The MANUS response curves come from one recorded motion, analyzed on a 13 ms grid.
- Piano. The concluding paragraph in the tactile feedback project describes the fixed-wrist sweep recorded in `content/keystrokes.json`, one press per condition.
- Tactile support. The side-by-side video shows scene 02 of W01 Load Reflex v61, frames 224–446 at 25 fps. In this trial the rule-based reflex restored support. The text describes a separate failed little-finger trial from scene 03. The sensor delay clip shows five independent simulated presses. The third clip is a separate Wave grasp simulation comparing a fixed grip with two fingertip adjustments at the same initial part pose. The second push is shown at one-third speed.
- SVSDF. The paired Neon frames are from the returned middle trajectory in the local replay (neon-staged-middle-diagnostic, result 76c3fc0ca01044b9f6a76b8c020c1bd7a92f38b4b5fc51793696f4e3a2a31fee). The timestamps are knots 100 and 145, zero-based. The reference positions are 44.967 m apart. The angles compare the two velocity directions and the two rotated body-up axes in 3D, independently. The trajectory fitting pass did not include collision constraints. The blue swept volume is from two earlier slow-motion excerpts of a simulated GO2 turn.
- Rokid. The 78-second cloud demo (Rokid-Public, take 9f0671) pairs the web monitor with the official glasses preview. The ring is simulated. It uses synthetic images, replayed recognition and scripted inspector inputs. The two details show garment comparison and the saved purchase receipt.
- AgentCraft. The camera view at 102.0 s and the model in the 3D viewer at 351.15 s are close-ups from the 2025 competition recording. The image-to-3D request appears at 120 s, and the new model is loaded by 210 s. The input is a flat picture. The separate voice-layout excerpt cuts from 321–325 s to 349–354.5 s and omits the processing delay. The award photo is linked below the article.
- ATEC. The two-policy method comes from Team ATEpi’s Track 2 submission. The obstacle traversal score refers to the online competition. The video is a separate simulation test (v13_climb_cross_vx0.8_seed5) with the box already in position. It shows the crossing and recovery, without the push. Keep it separate from competition scoring and label any official submission footage only after verifying the complete run.
- Active vision. The two-stage comparison uses the original 224 × 224 PNGs from the paper figure sources (coin candidates v001 and the matched pair preview v010, 12 November). In episode 0 the external camera sees the coin at source frame 610 and the wrist camera sees the slot at frame 967. Each left input is a full-frame linear resize. On the right the coin crop spans 300 × 300 pixels and the wrist window spans 636 × 636. White boxes in each pair map the same 96 × 96 source square to outward-rounded input pixels. The magnifiers show these exact pixels without smoothing. These are offline examples. The separate full-field pixelation example uses coin_locate and coin_fullview_foveated from roadshow v003 with a supplied coin location. The coin video pairs raw_selected and the recorded 224 × 224 focus output from the November 6 paper supervision review v003. Both streams omit the same 16 transition frames and stop at 18.5 s. The 512-to-16 feature count refers to the separate TaskAlloc wrist review, episode 9 frame 233. The figure and video establish neither a speedup nor a policy success rate.
- Evo-RL. [Ye et al., Evo-RL, arXiv:2610.13345v4](https://arxiv.org/html/2610.13345v4), licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Figure 4A was cropped to the bolt insertion row, Figure 1 was resized and both were converted to WebP. The chart uses first-round attempt success rates from Figure 6a.
- Plasma. [Directional correlations and temperature dynamics](https://github.com/thematteroftime/agentic-md-for-dummies/tree/fb1d02c2bf17a3fef322b2c1f2c2480e633ac029/docs/images) are independent simulations. The thesis defense recording on slide 12 shows two simultaneous OVITO views of 1,000 particles. The excerpt covers 7.7–17.5 seconds at original speed. The ER4L crop links to the full six-panel Figure 15. The clip and the plot illustrate the phenomenon without assuming an identical run.
- Outside the lab. The prototype session is from AI Hackathon Tour at Shanghai Jiao Tong University. The AgentCraft booth photo bears the Rokid Spatial Joy 2025 mark and comes from [Lotto’s public portfolio](https://bonjour.bio/6wnis5). The Flux Hackathon S2 opening photo is credited to the [Nanjing University alumni report](https://alumni.nju.edu.cn/b3/52/c21685a832338/pagem.htm) and illustrates the event.

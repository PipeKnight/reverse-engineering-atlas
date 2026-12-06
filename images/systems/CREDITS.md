# Target-system logos

These files identify **where a catalog project currently claims it can run** after a remake, port or recompile. They are **not** original-host console marks. This repository's CC0 license does not cover these logos.

CC0 here applies to catalog text and original code only. The graphics in this folder remain trademarks (and, where noted, copyrighted works) of their owners. This atlas is not affiliated with Microsoft, Apple, Google, Sony Interactive Entertainment, the Linux kernel, Larry Ewing, or W3C. Showing a mark is identification of a stated runtime, not endorsement or a trademark license.

Do not relicense these files as CC0. Do not modify the marks beyond adding an SVG `viewBox` so they can be scaled. Render-time overlays may modestly retint the rasterized fill for contrast against the local cover (characteristic hue and shape stay) and add a hard dual stroke (saturated complement inner ring plus a black or white outer hook). Those adjustments are not part of the trademark and are not written back into these SVG files.

| File | Mark | Owner | Source | Redistribution notes |
| --- | --- | --- | --- | --- |
| `windows.svg` | Windows 11 four-pane logo | Microsoft | [Wikimedia Commons: Windows logo - 2021.svg](https://commons.wikimedia.org/wiki/File:Windows_logo_-_2021.svg) (official four-pane geometry; Commons tags it PD-textlogo) | Windows is a trademark of Microsoft. Microsoft's trademark guidelines generally require a license to use the logo. Kept here only to identify Windows as a stated runtime. **Not CC0.** |
| `linux.svg` | Tux | Larry Ewing / Linux kernel | [Linux kernel `Documentation/images/logo.svg`](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/images/logo.svg) | Kernel `COPYING-logo` permits use of Tux with attribution to Larry Ewing and The GIMP. **Not CC0.** |
| `macos.svg` | Apple logo | Apple Inc. | [Wikimedia Commons: Apple logo black.svg](https://commons.wikimedia.org/wiki/File:Apple_logo_black.svg) (official Apple silhouette) | Apple, Mac and macOS are trademarks of Apple Inc. Apple's guidelines generally forbid third-party use of the Apple Logo without a written license; the mark is used here only to identify macOS as a stated runtime. **Not CC0.** |
| `ios.svg` | iPhone silhouette | Apple Inc. | [Wikimedia Commons: IPhone.svg](https://commons.wikimedia.org/wiki/File:IPhone.svg) | Official iPhone product outline used as the iOS symbol (no “iOS” wordmark). iPhone and iOS are trademarks of Apple Inc. **Not CC0.** |
| `android.svg` | Android robot | Google LLC | [Wikimedia Commons: Android robot.svg](https://commons.wikimedia.org/wiki/File:Android_robot.svg) (from Google brand resources) | Android is a trademark of Google LLC. The Android robot is reproduced from work created and shared by Google and used according to the [Creative Commons 3.0 Attribution License](https://creativecommons.org/licenses/by/3.0/). **Not CC0.** |
| `web.svg` | HTML5 badge | W3C | [W3C HTML5 Badge SVG](https://www.w3.org/html/logo/downloads/HTML5_Badge.svg) | HTML5 badge from W3C, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Shield-and-5 only; the “HTML” wordmark is not used. **Not CC0.** |
| `ps5.svg` | PlayStation symbols | Sony Interactive Entertainment | [Wikimedia Commons: PlayStation logo.svg](https://commons.wikimedia.org/wiki/File:PlayStation_logo.svg) | PlayStation is a trademark of Sony Interactive Entertainment. Used only to identify PlayStation 5 as a stated runtime. **Not CC0.** |

## Pipeline

1. Evidence lives in `data.json` notes, `descriptions.json` English summaries, and (optionally) a fetched project README via `python3 build_target_systems.py --fetch-readmes`.
2. `python3 build_target_systems.py` writes `target_systems.json`.
3. `python3 render.py` composites the icons onto a **copy** of the cover (bottom-right, modest fill retint + dual hard reverse-color hook) and writes `images/badged/`. Cover originals and these SVG sources are never overwritten. Rows with no cover get a small icon strip only.
4. `python3 validate.py` and `python3 -m unittest test_discovery`.

Do not invent a logo when the project does not name a runtime. Do not mark the original host (Switch 2, N64, PS1, arcade, …) unless that host is also the **current** runnable target.

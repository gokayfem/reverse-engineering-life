# Reverse Engineering Life

[![Reverse Engineering Life over Rain rings on a pond](web/covers/21-sm.jpg)](web/covers/21.jpg)

A procedural film by **gokaygokay** · 10 minutes · 1920 × 1080 · 24 fps · stereo

A dust disk collapses into a bead of water. A cell divides and the trails of a colony turn into fibres. A ring appears in a tree, a bearing, a universal joint, and the last view of the sky.

## Explore the work

Open [film/studio.html](film/studio.html) from a local checkout in a WebGL2 browser. The [seven micro life studies](film/README.md) run offline. Try **New seed** in *Inheritance* and compare how the two populations change. The simulations are artistic interpretations.

To use the film player and the [21 cover choices](web/covers.html), run the following from the repository root with Python 3.9 or newer.

```sh
python3 serve.py
```

Open [127.0.0.1:8765](http://127.0.0.1:8765/). The ten-minute cut holds **Rain rings on a pond** for 12 frames (0.500 s) before the sky appears. The player starts with the same poster. The studies and cover picker work immediately. The player enables movie playback when it finds a local render. The player’s source downloads use the current Git commit in a clone or the public repository when running from an extracted ZIP. Changing a cover saves a local preference under `release/life/`.

## Render on Apple silicon

The film uses Metal, the Xcode command line tools, Google Chrome with WebGL2, FFmpeg with VideoToolbox and libx264, Homebrew jpeg-turbo, Node.js 20 or newer, and Python with NumPy. The build scripts expect Homebrew under `/opt/homebrew`. Pillow and the macOS Helvetica Neue font are used to regenerate the title mask. The original mask is included.

```sh
brew install ffmpeg jpeg-turbo
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
npm ci
npm test
```

Run the command for the cut you want. The two builds share the `cut/` folder, so run them one at a time.

| Command | Result |
| --- | --- |
| `npm run render` | Ten-minute master at `release/life/reverse-engineering-life-10min.mp4` |
| `npm run short` | One-minute cut at `release/life/reverse-engineering-life.mp4` |
| `npm run cover` | 8K shader and white type downsampled to `cover/render-3840.png` and `cover/pond-4k.jpg` |
| `npm run score` | Synthesize the stereo score in `ascension.wav` at 48 kHz |
| `npm run studio` | Updated offline studio after editing micro life shaders |
| `python3 check.py` | Check the finished ten-minute master, timestamps, chapters, audio and full decode |

The repository includes the source, title mask, cover images and previews. MP4s, generated audio and intermediate renders stay local. Allow several gigabytes of free space for a full render. Results can vary slightly with GPU and browser versions.

## Edit the film

- [Cues.csv](Cues.csv) lists all 246 shots, starting frames, source versions and incoming transitions. The 244 distinct inputs include 237 approved [GLSL studies](studies/) and seven micro life scenes. The sky returns twice. The universal joint starts at 08:38.
- [order.py](order.py) defines the cut in half-second beats. After editing it, run `python3 edit.py` to rebuild [reel.json](reel.json), the Metal renderer’s `reel.txt`, the cue sheet, the opening title mask and chapter markers. The renderer uses ten chapters of 1,440 frames each.
- [produce.cjs](produce.cjs) renders micro life shots. [cache.cjs](cache.cjs) captures the study versions and sampling settings recorded in [snapshot.json](snapshot.json). The renderer reads length-prefixed JPEG sequences in `plates/`.
- [movie.mm](movie.mm) samples each sequence and drives the two clocks during a transition. [current.metal](current.metal) handles the camera moves, pigment mapping, transitions, particle rendering, titles and color.
- [score.py](score.py) and [voices.py](voices.py) synthesize *Conservation*, the original piano, bell and sound design layers. [ascension.py](ascension.py) builds the new *Ascension* score around them at 120 BPM with detuned vowel synthesis, glass arpeggios, stereo reverb and a pulsing bass line. Run `python3 ascension.py --chapter 10` to audition the last minute separately. [short/score.py](short/score.py) generates *Substrate* for the one-minute edit.
- [cover/](cover/) contains the separate approved pond shader, sampled at 1.36 seconds, and its type settings. To refresh the 20 stills from a rendered master, run `(cd cover && node extract.cjs)`. To replace the selected cover with a new title render, copy `cover/pond-4k.jpg` and `cover/render-960.jpg` to `web/covers/21.jpg` and `web/covers/21-sm.jpg` respectively.

The feature build reuses existing plates, rendered chapters and score. When a shader changes, remove that plate’s generated .json and .seq files and any affected chapter movies under `parts/`. For a new edit, clear rendered chapters, `conservation.wav` and `ascension.wav` before rebuilding. If upgrading from the original cut, remove `parts/part-01.mp4` so the first chapter is rebuilt with the cover.

## Sources and credits

The feature uses the approved library as it stood on 12 December 2026. Fourteen studies of animals, animal materials and a portrait supply pigment only. The compositor maps those colors onto microscopic structures. The vent shot omits tube worms. The original shader sources remain available for editing.

The pond shader was approved after the first cut. [encode.sh](encode.sh) places [the lossless 1080p cover](cover/opening.png) over frames 0–11 of the feature. The original score timing and the remaining 14,388 frames stay on the same clock. To update the embedded image, use the new `cover/render-1920.png` as `cover/opening.png` and rebuild the first chapter. The [universal joint study](https://x.com/gokayfem/status/2131692150463271202) and the [micro life references](film/README.md) provide context for the film. All frames were rendered from code.

See the [original study credits](credit.md), [license](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md). The credits cover the wider GLSL library and some links refer to paths in [glsl-studies](https://github.com/gokayfem/glsl-studies).

## Citation

If you use this repository in your work, please cite it using the BibTeX below or the [citation metadata](CITATION.cff). Please also cite any third-party work you use.

Repository maintained by [Gökay Aydoğan](https://www.researchgate.net/profile/Goekay-Aydogan-2) at [fal.ai](https://fal.ai) ([ORCID](https://orcid.org/0000-0002-2343-9433) · [gokay@fal.ai](mailto:gokay@fal.ai)).

<details>
<summary>📚 <i>BibTeX</i></summary>

```bibtex
@misc{aydogan2026reverseengineeringlife,
  author       = {Gökay Aydoğan},
  title        = {{Reverse Engineering Life}},
  year         = {2026},
  howpublished = {\url{https://github.com/gokayfem/reverse-engineering-life}},
  note         = {GitHub repository, fal.ai},
  url          = {https://github.com/gokayfem/reverse-engineering-life}
}
```

</details>

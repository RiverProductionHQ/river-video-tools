# River Video Tools

[Русский](README.ru.md) · [Download ZIP](https://github.com/RiverProductionHQ/river-video-tools/archive/refs/heads/main.zip)

Reframe a local clip for vertical, square or widescreen video. Keep the whole picture with a soft background, use black bars or crop to the center. Export H.264 MP4 with optional AAC audio.

![Black bars, center crop and blurred background on the same square frame](modes.jpg)

*From left to right — pad, crop and blur. Source animation made with [Flow Lite](https://github.com/RiverProductionHQ/river-flow-lite).*

## Try it

Use Python 3.10+ and FFmpeg 7.1+ with ffprobe, libx264 and AAC on PATH. No Python packages required. Start with a trusted local SDR clip.

```sh
python video.py input.webm
python video.py input.webm vertical.mp4 --shape portrait --mode blur
python video.py input.webm teaser.mp4 --shape square --mode crop --start 1 --duration 3 --mute
python video.py input.webm wide.mp4 --shape landscape --mode pad --edge 720
```

The first command prints JSON with codecs, dimensions and duration when available. Specify a new MP4 path to encode.

| Option | Choices |
|---|---|
| `--shape` | portrait (9∶16), square (1∶1), landscape (16∶9) |
| `--edge` | Short edge of 360, 720 or 1080 pixels |
| `--mode` | blur, crop or pad |
| `--start` and `--duration` | Seconds, including decimals |
| `--mute` | Drop audio. Otherwise keep the first audio track, if present |

Crop uses the frame center. Check faces and titles after trimming. The output excludes extra audio tracks, chapters and subtitle streams. Run [AutoSubs](https://github.com/RiverProductionHQ/river-autosubs) on the final edit to add captions. Existing files are never overwritten.

Run `python -m unittest` for integration tests on a locally generated tone and test pattern.

---

[Report an issue](https://github.com/RiverProductionHQ/river-video-tools/issues) with your version and a small synthetic example. Keep credentials, private messages and client media out of reports.

[River Production](https://github.com/RiverProductionHQ) · [River Publisher](https://riverproduction.ru/produkty/river-publisher/) · [MIT license](LICENSE)

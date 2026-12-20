"""Reframe trusted local video files. Requires Python 3.10+ and FFmpeg 7.1+."""

import argparse
import json
import math
import subprocess
from pathlib import Path

SHAPES = {"portrait": (9, 16), "square": (1, 1), "landscape": (16, 9)}


def dimensions(shape, edge):
    a, b = SHAPES[shape]
    return tuple(round(side * edge / min(a, b) / 2) * 2 for side in (a, b))


def probe(source):
    command = [
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file",
        "-show_entries",
        "stream=codec_type,codec_name,width,height,sample_aspect_ratio:format=duration",
        "-of",
        "json",
        str(source.resolve(strict=True)),
    ]
    data = json.loads(subprocess.check_output(command))
    if not any(s.get("codec_type") == "video" for s in data["streams"]):
        raise ValueError("No video track found.")
    return data


def filters(shape, edge, mode):
    w, h = dimensions(shape, edge)

    def scale(strategy):
        return f"scale={w}:{h}:force_original_aspect_ratio={strategy}:force_divisible_by=2:reset_sar=1"

    fill = scale("increase") + f",crop={w}:{h}"
    fit = scale("decrease")
    if mode == "blur":
        return (
            f"[0:V:0]split=2[a][b];[a]{fill},gblur=sigma=25,eq=brightness=-0.16[bg];"
            f"[b]{fit}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,setsar=1[out]"
        )
    vf = fill if mode == "crop" else fit + f",pad={w}:{h}:(ow-iw)/2:(oh-ih)/2"
    return f"[0:V:0]{vf},setsar=1[out]"


def convert(
    source,
    dest,
    shape="portrait",
    edge=1080,
    mode="blur",
    start=0,
    duration=None,
    mute=False,
):
    if not source.is_file() or source.resolve() == dest.resolve():
        raise ValueError("Pick a local file and a different output path.")
    if dest.exists() or dest.suffix.lower() != ".mp4":
        raise ValueError("Choose a new .mp4 filename.")
    if (
        not math.isfinite(start)
        or start < 0
        or (duration is not None and (not math.isfinite(duration) or duration <= 0))
    ):
        raise ValueError("Use a nonnegative start and a positive duration in seconds.")
    info = probe(source)
    length = info.get("format", {}).get("duration")
    if length and start >= float(length):
        raise ValueError("Start is beyond the end of the video.")
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-n", "-protocol_whitelist", "file"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += [
        "-i",
        str(source.resolve()),
        "-filter_complex",
        filters(shape, edge, mode),
        "-map",
        "[out]",
    ]
    if not mute:
        cmd += ["-map", "0:a:0?", "-c:a", "aac", "-b:a", "160k"]
    if duration:
        cmd += ["-t", str(duration)]
    cmd += [
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-map_metadata",
        "-1",
        "-map_chapters",
        "-1",
        "-movflags",
        "+faststart",
        "-abort_on",
        "empty_output",
        str(dest.resolve()),
    ]
    subprocess.run(cmd, check=True)
    return probe(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", nargs="?", type=Path, help="Omit to inspect only")
    parser.add_argument("--shape", choices=SHAPES, default="portrait")
    parser.add_argument(
        "--edge",
        type=int,
        choices=[360, 720, 1080],
        default=1080,
        help="Short edge in pixels",
    )
    parser.add_argument("--mode", choices=["crop", "pad", "blur"], default="blur")
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--mute", action="store_true")
    args = parser.parse_args()
    try:
        if not args.input.is_file():
            raise ValueError("Input must be a local media file.")
        data = (
            probe(args.input)
            if args.output is None
            else convert(
                args.input,
                args.output,
                args.shape,
                args.edge,
                args.mode,
                args.start,
                args.duration,
                args.mute,
            )
        )
        print(json.dumps(data, indent=2))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

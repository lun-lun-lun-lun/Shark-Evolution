"""Record the water bake-off from Studio, then cut per-variant clips, stills and a contact sheet.

  python tools/record.py run --label high      wait for the HUD's corner markers, then record
  python tools/record.py split --label high    cut clips and stills, and collect BAKEOFF lines

Recording uses the ffmpeg that ships with imageio-ffmpeg (gdigrab), so Studio must stay
uncovered on screen while it runs. Segment times come from the BAKEOFF_MARK lines that Studio
writes to its newest log file.
"""

import argparse
import ctypes
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageGrab

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "recordings"
LOG_DIR = Path(os.environ["LOCALAPPDATA"]) / "Roblox" / "logs"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
VARIANTS = ["Off", "M0", "M1", "M2", "T"]
LEGS = ["deep", "skim", "rays", "watch", "follow", "above", "foam", "boost"]
# ffmpeg starts grabbing a moment after the process launches.
CAPTURE_LATENCY = 0.35

LINE_TIME = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)Z")
MARK = re.compile(r"BAKEOFF_MARK\|variant=([^|]*)\|leg=([^|]*)\|kind=(\w+)")
RESULT = re.compile(r"(BAKEOFF\|variant=.*)$")


def dpi_aware() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass


def find_viewport(image: Image.Image) -> tuple[int, int, int, int] | None:
    pixels = np.asarray(image.convert("RGB")).astype(int)
    mask = (pixels[..., 0] > 225) & (pixels[..., 1] < 40) & (pixels[..., 2] > 225)
    if mask.sum() < 200:
        return None
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    if x1 - x0 < 400 or y1 - y0 < 300:
        return None
    corners = [(x0, y0), (x1 - 1, y0), (x0, y1 - 1), (x1 - 1, y1 - 1)]
    near = sum(1 for cx, cy in corners if mask[max(cy - 24, 0) : cy + 25, max(cx - 24, 0) : cx + 25].any())
    return (int(x0), int(y0), int(x1), int(y1)) if near >= 3 else None


def cmd_run(args: argparse.Namespace) -> None:
    dpi_aware()
    OUT.mkdir(exist_ok=True)
    deadline = time.time() + args.wait
    rect = None
    print(f"Waiting up to {args.wait:.0f} s for the viewport markers...", flush=True)
    while time.time() < deadline and rect is None:
        rect = find_viewport(ImageGrab.grab())
        if rect is None:
            time.sleep(0.3)
    if rect is None:
        sys.exit("No viewport markers found. Is the bake-off intro on screen and Studio uncovered?")
    x0, y0, x1, y1 = rect
    width, height = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    video = OUT / f"{args.label}.mp4"
    command = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "gdigrab", "-framerate", str(args.fps),
        "-offset_x", str(x0), "-offset_y", str(y0), "-video_size", f"{width}x{height}",
        "-draw_mouse", "0", "-i", "desktop",
        "-t", str(args.seconds),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
        str(video),
    ]
    print(f"Recording {width}x{height} at ({x0}, {y0}) for {args.seconds:.0f} s -> {video}", flush=True)
    started = time.time() + CAPTURE_LATENCY
    subprocess.run(command, check=True)
    meta = {"label": args.label, "rect": [x0, y0, width, height], "started": started, "fps": args.fps, "seconds": args.seconds}
    (OUT / f"{args.label}.json").write_text(json.dumps(meta, indent=2))
    print("Done.")


def find_log(start: float, end: float) -> Path:
    """The Studio log holding marks from the recording. With several Studio windows open, the
    newest log isn't necessarily the one the playtest wrote to."""
    logs = sorted(LOG_DIR.glob("*Studio*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
    for log in logs:
        if log.stat().st_mtime < start:
            continue
        marks, _ = read_log(log, start, end)
        if marks:
            return log
    sys.exit("No Studio log written during the recording has BAKEOFF_MARK lines.")


def read_log(log: Path, start: float, end: float):
    marks, results = [], []
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        stamp = LINE_TIME.match(line)
        if not stamp:
            continue
        when = dt.datetime.fromisoformat(stamp.group(1)).replace(tzinfo=dt.timezone.utc).timestamp()
        if not start - 5 <= when <= end + 5:
            continue
        mark = MARK.search(line)
        if mark:
            marks.append({"time": when, "variant": mark.group(1), "leg": mark.group(2), "kind": mark.group(3)})
        result = RESULT.search(line)
        if result:
            fields = dict(part.split("=", 1) for part in result.group(1).split("|")[1:] if "=" in part)
            results.append(fields)
    return marks, results


def grab_frame(capture: cv2.VideoCapture, seconds: float, width: int | None) -> Image.Image | None:
    capture.set(cv2.CAP_PROP_POS_MSEC, max(seconds, 0) * 1000)
    ok, frame = capture.read()
    if not ok:
        return None
    if width:
        frame = frame[:, :width]
    return Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))


def contact_sheet(stills: dict, label: str, path: Path) -> None:
    sample = next(iter(stills.values()))
    thumb_w = 384
    thumb_h = round(thumb_w * sample.height / sample.width)
    gutter, left, top = 6, 70, 62
    font = ImageFont.load_default(size=18)
    sheet = Image.new("RGB", (left + len(LEGS) * (thumb_w + gutter), top + len(VARIANTS) * (thumb_h + gutter)), (18, 22, 28))
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 8), label, fill=(255, 255, 255), font=font)
    for column, leg in enumerate(LEGS):
        draw.text((left + column * (thumb_w + gutter) + 6, 36), leg, fill=(220, 230, 240), font=font)
    for row, variant in enumerate(VARIANTS):
        y = top + row * (thumb_h + gutter)
        draw.text((10, y + thumb_h // 2 - 10), variant, fill=(255, 255, 255), font=font)
        for column, leg in enumerate(LEGS):
            image = stills.get((variant, leg))
            if image is not None:
                sheet.paste(image.resize((thumb_w, thumb_h), Image.LANCZOS), (left + column * (thumb_w + gutter), y))
    sheet.save(path)


def cmd_split(args: argparse.Namespace) -> None:
    meta = json.loads((OUT / f"{args.label}.json").read_text())
    video = OUT / f"{args.label}.mp4"
    start, end = meta["started"], meta["started"] + meta["seconds"]
    log = Path(args.log) if args.log else find_log(start, end)
    marks, results = read_log(log, start, end)
    if not marks:
        sys.exit(f"No BAKEOFF_MARK lines in {log} during the recording.")
    print(f"{len(marks)} marks and {len(results)} result lines from {log.name}")

    clip_dir = OUT / args.label
    clip_dir.mkdir(exist_ok=True)
    capture = cv2.VideoCapture(str(video))
    stills: dict = {}
    for index, mark in enumerate(marks):
        next_time = marks[index + 1]["time"] if index + 1 < len(marks) else end
        offset = mark["time"] - start
        if mark["kind"] == "leg":
            image = grab_frame(capture, offset + (next_time - mark["time"]) * 0.55, args.width)
            if image is not None:
                stills[(mark["variant"], mark["leg"])] = image
                image.save(clip_dir / f"{mark['variant']}_{mark['leg']}.png")
        if mark["kind"] == "gap":
            following = [m for m in marks[index + 1 :] if m["kind"] in ("gap", "done")]
            clip_end = following[0]["time"] if following else end
            subprocess.run(
                [
                    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{max(offset, 0):.2f}", "-i", str(video), "-t", f"{clip_end - mark['time']:.2f}",
                    "-vf", (f"crop={args.width}:ih:0:0," if args.width else "") + "scale=-2:720",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
                    str(clip_dir / f"{mark['variant']}.mp4"),
                ],
                check=True,
            )
    capture.release()
    contact_sheet(stills, f"Water bake-off, {args.label} graphics", OUT / f"contact_{args.label}.png")
    (OUT / f"results_{args.label}.json").write_text(json.dumps(results, indent=2))
    print(f"Wrote clips and stills to {clip_dir}, contact_{args.label}.png and results_{args.label}.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("--label", required=True)
    run.add_argument("--seconds", type=float, default=510)
    run.add_argument("--fps", type=int, default=30)
    run.add_argument("--wait", type=float, default=120)
    run.set_defaults(func=cmd_run)
    split = sub.add_parser("split")
    split.add_argument("--label", required=True)
    split.add_argument("--log", help="Studio log file (default: the one holding the recording's marks)")
    split.add_argument("--width", type=int, help="keep only the left WIDTH pixels, to cut out a window covering the right side")
    split.set_defaults(func=cmd_split)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

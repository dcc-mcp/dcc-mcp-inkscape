"""Compose exported Inkscape PNGs into an assembly film.

This is an assembly film, not a screen recording: only PNGs exported by the
native Inkscape gateway are composited, and every frame is labeled as such.
"""

import argparse
import subprocess
from pathlib import Path

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "/Library/Fonts/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
)


def find_font(size):
    """Load a scalable font from common platform locations, or fall back."""
    for candidate in FONT_CANDIDATES:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def smooth(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3 - 2 * value)


def compose(root, width, output):
    fps, duration = 24, 12
    height = width * 9 // 16
    small = find_font(max(9, width // 100))
    large = find_font(width // 32)
    images = [
        [Image.open(root / "artwork" / ("resonance-{}-{:02d}.png".format(i, s))).convert("RGB") for s in (1, 2, 3)]
        for i in (1, 2, 3)
    ]
    frames = root / "video-frames"
    frames.mkdir(parents=True, exist_ok=True)
    for f in range(fps * duration):
        t = f / fps
        canvas = Image.new("RGB", (width, height), "#0b121c")
        draw = ImageDraw.Draw(canvas)
        draw.text((width * 0.045, height * 0.045), "RESONANCE ATLAS", font=large, fill="#f0eadc")
        draw.text(
            (width * 0.045, height * 0.92),
            "INKSCAPE NATIVE VECTORS  /  ASSEMBLY FILM  /  NOT A SCREEN RECORDING",
            font=small,
            fill="#aab7c3",
        )
        if t < 8:
            idx = min(2, int(t / 2.6667))
            local = t - idx * 2.6667
            blend1 = smooth((local - 0.2) / 0.75)
            blend2 = smooth((local - 1.15) / 0.6)
            image = Image.blend(images[idx][0], images[idx][1], blend1)
            image = Image.blend(image, images[idx][2], blend2)
            ph = int(height * 0.72 * (1 + 0.025 * smooth(local / 2.6)))
            pw = ph * 3 // 4
            image = image.resize((pw, ph), Image.Resampling.LANCZOS)
            x = int(width * 0.54 - pw / 2)
            y = int(height * 0.52 - ph / 2)
            canvas.paste(image, (x, y))
            draw = ImageDraw.Draw(canvas)
            labels = ("01  PHASE / LOCKED", "02  BETWEEN / WAVES", "03  AFTER / SOUND")
            draw.text((width * 0.045, height * 0.42), labels[idx], font=small, fill="#d2ff60")
            for j, word in enumerate(("MEASUREMENT GRID", "SIGNAL GEOMETRY", "EDITORIAL TYPE")):
                active = local > (0, 0.2, 1.15)[j]
                draw.text(
                    (width * 0.045, height * (0.49 + j * 0.04)),
                    word,
                    font=small,
                    fill="#f0eadc" if active else "#465463",
                )
        else:
            ph = int(height * 0.7)
            pw = ph * 3 // 4
            gap = int(width * 0.025)
            total = 3 * pw + 2 * gap
            for i in range(3):
                image = images[i][2].resize((pw, ph), Image.Resampling.LANCZOS)
                y = int(height * 0.18 + (1 - smooth((t - 8 - i * 0.18) / 0.8)) * height * 0.75)
                canvas.paste(image, ((width - total) // 2 + i * (pw + gap), y))
        canvas.save(frames / "{:04d}.png".format(f))
        if f in (12, 36, 60, 92, 124, 156, 188, 220, 252, 280):
            canvas.save(root / "frame-{:04d}.png".format(f))

    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(frames / "%04d.png"),
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(output),
        ],
        check=True,
    )
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(output), "-f", "null", "-"], check=True)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(output)],
        capture_output=True,
        text=True,
        check=True,
    )
    (root / "video-{}-probe.json".format(width)).write_text(probe.stdout)
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Directory holding exported artwork PNGs.")
    parser.add_argument("--width", type=int, default=1280, help="Output video width in pixels.")
    parser.add_argument("--output", type=Path, default=None, help="Output video path (default: under root).")
    args = parser.parse_args(argv)
    args.root.mkdir(parents=True, exist_ok=True)
    output = args.output or args.root / "resonance-atlas-{}.mp4".format(args.width)
    output.parent.mkdir(parents=True, exist_ok=True)
    print(compose(args.root, args.width, output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

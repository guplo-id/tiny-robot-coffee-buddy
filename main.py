"""Tiny Robot Coffee Buddy Art Jam — entry program.

Writes our AI-generated robot picture to /output/entry.png.

The picture (robot.png, shipped beside this file) is an original
AI-generated image made for this bounty: a tiny cream-and-copper robot
with big glowing amber eyes and a gentle smile, cradling a steaming
ceramic cup of coffee with both stubby hands, in warm golden morning
light against a soft peach bokeh background with a small potted plant
at the edge. The program runs offline: it only copies the bundled
image bytes to the output path, so the run is fully deterministic and
needs no network.

Gate the output must satisfy (see RULES.txt):
  - a whole PNG, at most 1,048,576 bytes, at most 1024 x 1024 pixels.
Our robot.png is a 1024 x 1024 PNG of 643,717 bytes, inside the caps.
"""

import hashlib
import os
import shutil
import stat
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_IMAGE = os.path.join(HERE, "robot.png")
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")


def validate_png(path):
    """Check the bundled image is a whole PNG inside the gate caps.

    Returns (width, height). Raises ValueError with a plain reason otherwise,
    so a bad image fails loudly here instead of being rejected by the gate.
    """
    with open(path, "rb") as f:
        head = f.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    if width > 1024 or height > 1024:
        raise ValueError(f"image is {width}x{height}, over the 1024x1024 cap")
    return width, height


def main() -> int:
    if not os.path.isfile(SOURCE_IMAGE):
        print(f"missing bundled image: {SOURCE_IMAGE}", file=sys.stderr)
        return 1
    size = os.path.getsize(SOURCE_IMAGE)
    if size > 1_048_576:
        print(f"bundled image is {size} bytes, over the 1 MiB cap", file=sys.stderr)
        return 1
    try:
        width, height = validate_png(SOURCE_IMAGE)
    except (OSError, ValueError) as exc:
        print(f"bundled image failed validation: {exc}", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE_IMAGE, OUTPUT_PATH)
    # The grader collects outputs as another user: leave it world-readable.
    os.chmod(OUTPUT_PATH, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    # Verify the written output is byte-identical to the shipped image.
    with open(OUTPUT_PATH, "rb") as f:
        out_digest = hashlib.sha256(f.read()).hexdigest()
    with open(SOURCE_IMAGE, "rb") as f:
        src_digest = hashlib.sha256(f.read()).hexdigest()
    if out_digest != src_digest:
        print(
            f"output verification failed: {OUTPUT_PATH} sha256 {out_digest} "
            f"!= shipped image sha256 {src_digest}",
            file=sys.stderr,
        )
        return 1
    size = os.path.getsize(OUTPUT_PATH)
    print(f"wrote {OUTPUT_PATH} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

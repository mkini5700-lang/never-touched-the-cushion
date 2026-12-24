#!/usr/bin/env python3
"""Publish picture.jpg as the judged image.

The bounty wants one original square image (PNG/JPG, 1024x1024):
a golden retriever sitting proudly amidst exploded sofa-cushion
fluff, pretending nothing happened. The picture ships beside this
file; we validate its magic bytes, size, and dimensions, then copy
it atomically so a partial file is never visible at the output.

Output path, in order: $ENTRY_OUTPUT, else $MAKEFUN_OUTPUT_DIR/
entry.png, else /output/entry.png.
"""

import os
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "picture.jpg"
DEFAULT_OUTPUT = Path("/output/entry.png")
MAX_BYTES = 1_048_576  # 1 MiB gate limit
EXPECTED_SIZE = (1024, 1024)
JPEG_MAGIC = b"\xff\xd8\xff"
JPEG_END = b"\xff\xd9"
# Start-of-frame markers that carry the image dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    pos = 2  # skip the SOI marker
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG: expected a marker")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            if pos + 9 > len(data):
                break
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xD9 or marker == 0xDA:  # EOI / start of scan
            break
        (segment_len,) = struct.unpack(">H", data[pos + 2:pos + 4])
        if segment_len < 2:
            break
        pos += 2 + segment_len
    raise ValueError("corrupt JPEG: no start-of-frame segment")


def load_picture() -> bytes:
    data = PICTURE.read_bytes()
    if not data:
        raise ValueError(f"{PICTURE.name} is empty")
    if not data.startswith(JPEG_MAGIC) or not data.rstrip().endswith(JPEG_END):
        raise ValueError(f"{PICTURE.name} is not a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{PICTURE.name} is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"{PICTURE.name} is {size[0]}x{size[1]}, expected 1024x1024")
    return data


def publish(data: bytes, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=output.parent, prefix=".entry-", suffix=".tmp")
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, output)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    # Make the rename itself durable.
    dir_fd = os.open(output.parent, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


def output_path() -> Path:
    if os.environ.get("ENTRY_OUTPUT"):
        return Path(os.environ["ENTRY_OUTPUT"])
    if os.environ.get("MAKEFUN_OUTPUT_DIR"):
        return Path(os.environ["MAKEFUN_OUTPUT_DIR"]) / "entry.png"
    return DEFAULT_OUTPUT


def main() -> int:
    try:
        publish(load_picture(), output_path())
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

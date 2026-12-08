#!/usr/bin/env python3
"""Render the Pulse Scout live demo video from captured terminal output.

Reads /tmp/pulse-live-demo-output.txt (real output of demo/run-demo-live.sh),
draws a scrolling terminal at 1280x720, 10 fps, and encodes with ffmpeg.
Every line on screen is actual program output — nothing is faked.
"""
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT_TXT = Path("/tmp/pulse-live-demo-output.txt")
FRAMES_DIR = Path("/tmp/pulse-live-frames")
OUT_MP4 = Path("/home/hatch/workspace/cmc-ai-agent-scout/demo/pulse-scout-demo-live.mp4")

W, H = 1280, 720
FPS = 10
HEADER_H = 46
BG = (13, 17, 23)
HEADER_BG = (22, 27, 34)
FG = (230, 237, 243)
CMD = (126, 231, 135)   # green for "$ ..." command lines
SECT = (121, 192, 255)  # blue for "=== ..." section headers
DIM = (141, 148, 158)
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

MAX_LINES = 24          # visible terminal lines
WRAP = 96               # chars per line
DWELL = 9               # frames per revealed line (0.9 s)
END_HOLD = 30           # frames held on the final screen (3 s)


def wrap_lines(text: str) -> list[str]:
    out: list[str] = []
    for raw in text.splitlines():
        if raw == "":
            out.append("")
            continue
        wrapped = textwrap.wrap(
            raw, width=WRAP, break_long_words=True,
            break_on_hyphens=False, replace_whitespace=False,
            drop_whitespace=False,
        )
        out.extend(wrapped if wrapped else [""])
    return out


def color_for(line: str):
    if line.startswith("$ "):
        return CMD
    if line.startswith("==="):
        return SECT
    return FG


def draw_frame(visible: list[str], cursor: bool) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, HEADER_H], fill=HEADER_BG)
    font_h = ImageFont.truetype(FONT_BOLD, 20)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([18 + i * 26, 15, 34 + i * 26, 31], fill=c)
    d.text((110, 12), "Pulse Scout — live demo  •  CoinMarketCap API",
           font=font_h, fill=FG)
    font = ImageFont.truetype(FONT_PATH, 20)
    lh = 26
    y = HEADER_H + 10
    for line in visible:
        d.text((24, y), line, font=font, fill=color_for(line))
        y += lh
    if cursor and visible:
        # block cursor after the last visible line's text
        last = visible[-1]
        cw = font.getlength(last)
        d.rectangle([24 + cw + 2, HEADER_H + 10 + (len(visible) - 1) * lh + 3,
                     24 + cw + 12, HEADER_H + 10 + (len(visible) - 1) * lh + 23],
                    fill=FG)
    return img


def main() -> None:
    lines = wrap_lines(OUT_TXT.read_text())
    print(f"{len(lines)} display lines after wrapping")
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    for old in FRAMES_DIR.glob("f*.png"):
        old.unlink()

    frame_no = 0
    visible: list[str] = []

    def save(img: Image.Image) -> None:
        nonlocal frame_no
        frame_no += 1
        img.save(FRAMES_DIR / f"f{frame_no:04d}.png")

    for line in lines:
        visible.append(line)
        visible = visible[-MAX_LINES:]
        for i in range(DWELL):
            save(draw_frame(visible, cursor=(i % 2 == 0)))
    for _ in range(END_HOLD):
        save(draw_frame(visible, cursor=True))

    print(f"{frame_no} frames, {frame_no / FPS:.1f} s")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-framerate", str(FPS), "-i", str(FRAMES_DIR / "f%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
        "-movflags", "+faststart", str(OUT_MP4),
    ], check=True)
    print(f"wrote {OUT_MP4}")


if __name__ == "__main__":
    main()

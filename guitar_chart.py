#!/usr/bin/env python3
"""guitar-chart-png — one PNG guitar chord chart from a JSON song file.

Layout: title + subtitle, a grid of chord fingering diagrams on top, then
section-by-section chord-over-lyric lines below. Built for learners:
open chords, finger numbers inside the dots, barres drawn as bars.

Usage:
    python3 guitar_chart.py example.json [-o output.png]

Song JSON schema:
{
  "title": "Song title",
  "subtitle": "Key / time signature / capo notes ...",
  "chords": [
    {"name": "G", "fingering": "320003",
     "fingers": {"0": 2, "1": 1, "5": 3},          // string index (0 = low E) -> finger number
     "barres": [[2, 1, 5]]}                          // [fret, first_string_idx, last_string_idx]
  ],
  "sections": [
    {"title": "Verse",
     "lines": [
       {"chords": "G                    C", "lyric": "first line of lyrics ..."},
       {"note": "free-form note line, e.g. a bar-by-bar progression"}
     ]}
  ]
}

Fingering strings are written low-E -> high-e; "x" = muted, "0" = open.
Requires: Pillow (pip install pillow) and a CJK-capable font for
Chinese/Japanese lyrics (Noto Sans CJK recommended).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- fonts
_FONT_CANDIDATES = {
    "sans_b": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
    "mono": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ],
    "mono_b": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    ],
    "cjk": [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ],
    "cjk_b": [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    ],
}


def _font(kind, size):
    for path in _FONT_CANDIDATES[kind]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise FileNotFoundError(
        f"No font found for '{kind}'. Install DejaVu / Liberation / Noto Sans CJK, "
        f"or edit _FONT_CANDIDATES in this file."
    )


# ---------------------------------------------------------------- colors
W = 1240
BG = (255, 255, 255)
INK = (30, 30, 30)
CHORD_BLUE = (22, 74, 160)
GRAY = (150, 150, 150)
DARK = (90, 90, 90)


def draw_chord(d, x0, y0, name, fing, fingers, barres):
    """Draw one chord box: name, x/o markers, fret grid, barre bars, finger dots."""
    f_name = _font("sans_b", 25)
    f_mark = _font("sans_b", 17)
    f_num = _font("sans_b", 13)
    sw, fh = 22, 27
    box_w, box_h = 5 * sw, 5 * fh
    tw = d.textlength(name, font=f_name)
    d.text((x0 + box_w / 2 - tw / 2, y0), name, font=f_name, fill=INK)
    top = y0 + 36
    for i, ch in enumerate(fing):
        cx = x0 + i * sw
        if ch == "x":
            t = "\u00d7"
        elif ch == "0":
            t = "\u25cb"
        else:
            continue
        tw = d.textlength(t, font=f_mark)
        d.text((cx - tw / 2, top), t, font=f_mark, fill=INK)
    top += 24
    for r in range(6):
        y = top + r * fh
        d.line([(x0, y), (x0 + box_w, y)], fill=GRAY if r else INK, width=2 if r else 5)
    for c in range(6):
        x = x0 + c * sw
        d.line([(x, top), (x, top + box_h)], fill=INK, width=2)
    for fret, a, b in barres:
        y = top + (fret - 0.5) * fh
        d.rounded_rectangle([x0 + a * sw - 10, y - 8, x0 + b * sw + 10, y + 8], radius=8, fill=INK)
    for i, ch in enumerate(fing):
        if ch in "x0":
            continue
        fret = int(ch)
        cx, cy = x0 + i * sw, top + (fret - 0.5) * fh
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=INK)
        fgr = fingers.get(i, fingers.get(str(i)))
        if fgr:
            t = str(fgr)
            tw = d.textlength(t, font=f_num)
            d.text((cx - tw / 2, cy - 7), t, font=f_num, fill=(255, 255, 255))


def build_chart(song, out_path):
    chords = song.get("chords", [])
    sections = song.get("sections", [])

    # generous canvas, cropped to the used height at the end
    img = Image.new("RGB", (W, 6000), BG)
    d = ImageDraw.Draw(img)

    f_title = _font("cjk_b", 40)
    f_sub = _font("cjk", 24)
    f_sec = _font("cjk_b", 27)
    f_ch = _font("mono_b", 25)
    f_lyr = _font("cjk", 24)
    f_note = _font("cjk", 22)

    d.text((50, 30), song.get("title", "Untitled"), font=f_title, fill=INK)
    if song.get("subtitle"):
        d.text((50, 88), song["subtitle"], font=f_sub, fill=DARK)

    # --- chord grid, 6 per row ---
    gx, gy = 55, 150
    cell_w, cell_h = 190, 250
    for idx, c in enumerate(chords):
        row, col = divmod(idx, 6)
        draw_chord(
            d,
            gx + col * cell_w,
            gy + row * cell_h,
            c["name"],
            c["fingering"],
            c.get("fingers", {}),
            [tuple(b) for b in c.get("barres", [])],
        )
    rows = (len(chords) + 5) // 6
    y = gy + rows * cell_h + 30

    # --- sections ---
    for sec in sections:
        d.text((50, y), sec.get("title", ""), font=f_sec, fill=INK)
        y += 46
        for line in sec.get("lines", []):
            if "note" in line:
                d.text((56, y), line["note"], font=f_note, fill=DARK)
                y += 38
            else:
                d.text((56, y), line.get("chords", ""), font=f_ch, fill=CHORD_BLUE)
                y += 33
                d.text((56, y), line.get("lyric", ""), font=f_lyr, fill=INK)
                y += 48
        y += 6

    img.crop((0, 0, W, y + 20)).save(out_path)
    print(f"saved: {out_path} (height {y + 20}px)")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    src = Path(sys.argv[1])
    song = json.loads(src.read_text(encoding="utf-8"))
    out = song.get("output", src.with_suffix(".png").name)
    if "-o" in sys.argv:
        out = sys.argv[sys.argv.index("-o") + 1]
    build_chart(song, out)


if __name__ == "__main__":
    main()

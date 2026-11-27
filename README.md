# guitar-chart-png

**One PNG, whole song.** Generate a print-ready guitar chord chart from a small
JSON file: a grid of chord fingering diagrams on top, chord-over-lyric lines
below — the format learners actually practice from.

![Example output](example-chart.png)

## Why

Most chord sites give you either a wall of monospace text *or* a fingering
diagram page — never both, and never as one clean image you can save to your
phone, print, or drop into a lesson handout. This tool merges the two:

- **Chord grid** — every chord used in the song, with finger numbers inside
  the dots, × / ○ string markers and barre bars.
- **Chord-over-lyric body** — sections (Verse / Chorus / Bridge) with chords
  aligned above the lyric syllables they land on, plus free-form note lines
  for strumming patterns and structure.
- **One JSON in, one PNG out.** No GUI, no account, no telemetry.

## Quick start

```bash
pip install pillow
python3 guitar_chart.py example.json          # writes example-chart.png
python3 guitar_chart.py mysong.json -o out.png
```

You need a CJK-capable font if your lyrics are Chinese/Japanese (Noto Sans
CJK recommended); Latin-only songs work with DejaVu / Liberation fonts.
Font search paths live at the top of `guitar_chart.py` — edit them if your
system differs.

## Song JSON format

```jsonc
{
  "title": "Song title",
  "subtitle": "Key of G · 4/4 · Capo 2 · standard tuning",
  "chords": [
    {"name": "G", "fingering": "320003",
     "fingers": {"0": 2, "1": 1, "5": 3},   // string index (0 = low E) -> finger
     "barres": [[2, 1, 5]]}                  // [fret, first string, last string]
  ],
  "sections": [
    {"title": "Verse",
     "lines": [
       {"chords": "G              C", "lyric": "line of lyrics ..."},
       {"note": "Strumming: steady eighth notes."}
     ]}
  ]
}
```

Fingering strings run low-E → high-e; `x` = muted, `0` = open string.
Keep chord columns aligned with spaces in a monospace editor — what you
align is what you get.

## Screenshots

- `example-chart.png` — output of the bundled `example.json`.
- *(TODO before launch: add a real-song chart screenshot and a phone-view
  screenshot here.)*

## Support / Pro

This tool is free and MIT-licensed. If it saves you time:

- ⭐ Star the repo — it genuinely helps other learners find it.
- 💖 GitHub Sponsors: *(link placeholder — add once Sponsors is enabled)*
- **Done-for-you charts:** want a chart for a specific song, in your key,
  with your capo position, without writing JSON? A custom-chart service is
  available — *(link placeholder: Gumroad / contact)*. One song, one PNG,
  delivered ready to play.

## License

MIT — see `LICENSE`.

---

## 中文说明

**一张 PNG，就是一首歌的完整吉他谱。** 把歌曲写成一个小 JSON 文件，即可生成
可打印的和弦谱图：上方是全曲和弦指法图网格（点内带手指标号、横按画成横杠），
下方是按段落排版的「和弦对位歌词谱」，正是学琴的人真正照着练的格式。

```bash
pip install pillow
python3 guitar_chart.py example.json
```

JSON 格式见上文英文说明：`chords` 里写每个和弦的指法（6 弦→1 弦，x 为闷音、
0 为空弦）、手指编号与横按；`sections` 里逐行写和弦行与歌词行（在等宽编辑器
里把和弦对齐到落字的音节上方即可），也可用 `note` 行写扫弦、结构等备注。

免费、MIT 开源。需要为指定歌曲定做谱图（指定调、指定 Capo 品位、不用自己写
JSON）可走付费定制服务（链接占位，见上）。

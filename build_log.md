# Build log — news-image-20261129 v1

Built: Sunday 29 November 2026, ~12:10–12:30 WITA, in `~/workspace/news-image-20261129-v1/`.
Builder wrote all code fresh in-session; no previous entry's code files were read.

## Determinism (two runs of `python3 build_image.py`)
- Run 1 sha256: `f0f0477151d2f46d68abc20191716947445e7f97924b1bc1d3a724230b2d436b`
- Run 2 sha256: `f0f0477151d2f46d68abc20191716947445e7f97924b1bc1d3a724230b2d436b`
- Byte-identical: yes.

## Output
- `entry.png`: 1024×1024 px, PNG, 190,925 bytes (< 1 MiB limit).
- `main.py`: stdlib-only (`os`, `shutil`); copies bundled `entry.png` to `/output/entry.png`. Verified by running it: `/output/entry.png` sha256 matches the bundled file.

## Content
- 33 stories (research file listed 36; 3 excluded — see below), 7 regions, 18 sources, 16 fields.
- Featured (3): Falcon 9 / Cygnus NG-25 launch, Spain snap election, Davis Cup final Italy v Spain.
- Illustrated small (10): Hormuz tanker fire (CLAIM), Saudi missile intercept (CLAIM / REPORTED), Sahel analysis, chess Game 5, Qatar GP, Merseyside derby, Arsenal v Man City, Verica ancient king, cocaine in oranges, Indonesian film cash gaps.
- Numbered list: stories 14–33 in reading order, each with source + coloured status.
- UTC timeline: 8 entries (00:46–19:00). Pin map: 13 pins matching the illustrated stories.
- DATE CHECK box: 10 excluded stories with real dates (28 Nov / 27 Nov / 26 Nov) + NOT YET line (Spain result, Davis Cup, Qatar GP, chess Game 5, Cygnus launch, PL/NFL/NBA results).

## Excluded (from the research file's 36)
- #3 Taiwan local elections — vote held Sat 28 Nov; only the final count was Sun 29 Nov. Borderline → excluded per "when in doubt, exclude".
- #4 Victoria state election — vote held Sat 28 Nov; result confirmed Sun 29 Nov. Borderline → excluded.
- #28 Greens could become Victoria's official opposition — a direct consequence of the 28 Nov Victoria vote → excluded for the same reason.
- All three are named in the entry's DATE CHECK box with their real dates (Taiwan/Victoria votes Sat 28 Nov).

## Verification
- Zero truncation warnings on the final build (build script prints TRUNCATED for any wrapped headline/deck/list item that loses text).
- Visual check of the rendered image: masthead, stat strip, region bar, 3 featured cards, 10 small cards, map + timeline, numbered list 14–33, DATE CHECK box, footer legend — all present, no overlaps, page filled to the footer.

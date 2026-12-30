# Insurance course (יסודות הביטוח)

The course page `/insurance-fundamentals/` is generated. Edit the text files here, not the page.

- `n01.txt`–`n12.txt` units, `x1.txt` `x2.txt` sample exams, `cases.txt` case studies. One item per line; the first letter is the type (see `unit()` and `questions()` in `build.py`).
- `figs.js` diagrams, `page.py` page texts, `aud.json` start time of each podcast line.
- Build: `python3 build.py <gh-pages checkout> <this repo>/docs`. The shell and engine come from `organizational-behavior/index.html`. The build stops if that page changed in a way the replacements do not match, or if a question is incomplete.
- `audio.py` joins host recordings into one MP3 per unit. If you change a podcast line (`D` lines), record it again.

Facts are for 2026. The questions are original, not official exam questions.

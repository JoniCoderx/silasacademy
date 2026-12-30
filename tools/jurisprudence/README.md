# Jurisprudence course (/jurisprudence/)

- `n01.txt`–`n14.txt`: lessons, short questions, open questions (`O` limit|question, `A` answer, `K` checklist) and narration (`D`).
- `exams.txt`: three sample exams, five open questions each. `compare.txt`: thinker cards and curated pairs.
- `engine.js`: writing practice, comparison and exam screens. `figs.js`: diagrams. `page.py`: changes to the template page.
- `say.py`: the spoken lines of each unit (narration, then the cheat sheet). `aud.json` holds the start second of each line.
- `audio.py`: joins checked line recordings into one MP3 per unit (`a/nN.mp3`) and writes `aud.json`. Re-record a unit whenever its `D` or cheat lines change.

Build: `python3 tools/jurisprudence/build.py <site root> [<site root> ...]`

All questions and answers were written for this course. Narration is a computer voice (Chatterbox Multilingual, MIT licence, its built-in default voice).

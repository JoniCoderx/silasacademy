"""Narration lines of each unit: the D lines, then the cheat sheet. Shared by build.py and by the recording step."""
import os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__))
def plain(x): return re.sub(r'<[^>]+>', '', x)
def lines(n):
    d, c = [], []
    for l in open(os.path.join(HERE, f'n{n:02d}.txt'), encoding='utf8'):
        if l[:2] == 'D ': d.append(l[2:].strip())
        if l[:2] == 'C ':
            a, _, b = plain(l[2:].strip()).partition(' = '); c.append(f'{a}: {b}.')
    return d[:-1] + ['ועכשיו השליפים של היחידה, לשינון.'] + c + d[-1:]

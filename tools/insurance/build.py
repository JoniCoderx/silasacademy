#!/usr/bin/env python3
"""Builds /insurance-fundamentals/ from the text files in this folder.

Usage: python3 tools/insurance/build.py <site root> [<site root> ...]
The page shell and the course engine come from organizational-behavior/index.html,
so a fix there reaches this course on the next build. Every replacement must match
exactly once; the build stops if the template has changed.
Audio timings come from aud.json (start second of each podcast line).
"""
import json, os, re, sys, random, html
HERE = os.path.dirname(os.path.abspath(__file__))
SLUG, CID, NAME = 'insurance-fundamentals', 'insurance', 'יסודות הביטוח'
URL = f'https://silasacademy.com/{SLUG}/'
HOST = {'ח': 'חגית', 'מ': 'מהנדי'}
FIGS = {('n1', 'ארבע הדרכים להתמודד עם סיכון'): 'risk4', ('n3', 'פיגור בתשלום: סעיף 15'): 'lapse',
        ('n5', 'ביטוח חסר (תת־ביטוח): סעיף 60'): 'under', ('n5', 'תחלוף (סוברוגציה): סעיף 62'): 'subro',
        ('n7', 'אחריות מוחלטת: סעיפים 2 ו־3'): 'cars', ('n8', 'הסוכן כשלוח: חוק חוזה הביטוח, סעיפים 32–36'): 'agent',
        ('n10', 'שלושת הרבדים של הפנסיה'): 'tiers', ('n11', 'דמי פגיעה ונכות מעבודה'): 'work',
        ('n12', 'ביטוח משותף (קו־אינשורנס)'): 'trio'}
errors = []

def questions(rows, prefix, seed):
    """Q/+/-/= groups -> [{id,q,o,a,w,why}], with balanced, repeatable answer positions."""
    out, cur = [], None
    for k, v in rows:
        if k == 'Q': cur = {'q': v, 'ok': None, 'no': [], 'why': None}; out.append(cur)
        elif k == '+': cur['ok'] = v
        elif k == '-':
            o, _, w = v.partition(' ~ ')
            if not w: errors.append(f'{prefix}: no reason for "{v}"')
            cur['no'].append((o, w))
        elif k == '=': cur['why'] = v
    rnd = random.Random(seed); pos = []
    while len(pos) < len(out):
        p = [0, 1, 2, 3]; rnd.shuffle(p); pos += p
    res = []
    for n, (q, a) in enumerate(zip(out, pos), 1):
        if not q['ok'] or len(q['no']) != 3 or not q['why']: errors.append(f'{prefix}-{n}: incomplete')
        no = q['no'][:]; rnd.shuffle(no); no.insert(a, (q['ok'], ''))
        if len({o for o, _ in no}) != 4: errors.append(f'{prefix}-{n}: repeated option')
        res.append({'id': f'{prefix}-{n}', 'q': q['q'], 'o': [o for o, _ in no], 'a': a, 'w': [w for _, w in no], 'why': q['why']})
    return res

def rows(path):
    r = []
    for line in open(os.path.join(HERE, path), encoding='utf8'):
        line = line.rstrip('\n')
        if line.strip(): r.append((line[0], line[2:].strip()))
    return r

def unit(n):
    rr = rows(f'n{n:02d}.txt')
    uid, title, short, blurb, mnem = rr[0][1].split('|', 4)
    u = dict(id=uid, title=title, short=short, blurb=blurb, mnemonic=mnem, blocks=[], cheat=[], mcq=[], tf=[], scope=[], outScope=[])
    talk, B = [], u['blocks']
    for k, v in rr[1:]:
        if k == 'H':
            B.append({'t': 'h', 'x': v})
        elif k == 'P': B.append({'t': 'p', 'x': v})
        elif k == '!': B.append({'t': 'trap', 'x': v})
        elif k == '?': B.append({'t': 'exam', 'x': v})
        elif k == 'X': a, _, b = v.partition(' :: '); B.append({'t': 'example', 'title': a, 'x': b})
        elif k == 'S': a, _, b = v.partition('::'); B.append({'t': 'steps', 'title': a, 'x': b.split('|')})
        elif k == 'L': B.append({'t': 'list', 'x': v.split('|')})
        elif k == 'T': B.append({'t': 'table', 'head': v.split('|'), 'rows': []})
        elif k == 'R':
            c = v.split('|'); B[-1]['rows'].append(c)
            if len(c) != len(B[-1]['head']): errors.append(f'{uid}: table row width: {v[:60]}')
        elif k == 'C':
            if '=' not in v: errors.append(f'{uid}: cheat without =: {v}')
            u['cheat'].append(v)
        elif k == 'G':
            imp, ref, x, h = v.split('|'); u['scope'].append({'ref': ref, 'x': x, 'imp': int(imp), 'h': h})
        elif k == 'F':
            s, a, w = v.split('::'); u['tf'].append({'id': f'{uid}-t{len(u["tf"])+1}', 's': s, 'a': a.strip() == '+', 'why': w})
        elif k == 'D':
            who, _, x = v.partition(': '); talk.append({'s': HOST[who], 'x': x})
        elif k not in 'Q+-=': errors.append(f'{uid}: unknown line {k} {v[:40]}')
    # figures go right after their heading's first paragraph (or table)
    for (fu, h), fid in FIGS.items():
        if fu != uid: continue
        i = next((i for i, b in enumerate(B) if b['t'] == 'h' and b['x'] == h), None)
        if i is None: errors.append(f'{uid}: figure {fid} has no heading'); continue
        B.insert(i + 2, {'t': 'fig', 'id': fid})
    heads = [b['x'] for b in B if b['t'] == 'h']
    if len(set(heads)) != len(heads): errors.append(f'{uid}: repeated heading')
    for s in u['scope']:
        if s['h'] not in heads: errors.append(f'{uid}: scope heading missing: {s["h"]}')
    u['mcq'] = questions([r for r in rr if r[0] in 'Q+-='], uid, uid)
    return u, {'title': title, 'lines': talk}

def exam(f):
    rr = rows(f + '.txt'); eid, title, note = rr[0][1].split('|')
    return {'id': eid, 'title': title, 'note': note, 'mc': questions(rr[1:], eid, eid), 'tf': [], 'open': None}

def cases():
    out = []
    for k, v in rows('cases.txt'):
        if k == '#': i, t, x = v.split('|', 2); out.append({'id': i, 'title': t, 'text': x, 'qs': []})
        elif k == 'q': out[-1]['qs'].append({'q': v})
        elif k == 'a': out[-1]['qs'][-1]['model'] = v
        elif k == 'k': out[-1]['qs'][-1]['keys'] = v.split('|')
    return out

def load():
    units, talk = [], {}
    for n in range(1, 13):
        u, t = unit(n); units.append(u); talk[u['id']] = t
    p = os.path.join(HERE, 'aud.json')
    aud = json.load(open(p)) if os.path.exists(p) else {}
    for k, a in aud.items():
        if len(a['s']) != len(talk[k]['lines']): errors.append(f'{k}: recording has {len(a["s"])} lines, text has {len(talk[k]["lines"])}')
    return dict(units=units, exams=[exam('x1'), exam('x2')], open=cases(), talk=talk, aud=aud)

def check(C):
    qs = [q for u in C['units'] for q in u['mcq']] + [q for e in C['exams'] for q in e['mc']]
    if len({q['q'] for q in qs}) != len(qs): errors.append('repeated question text')
    blob = json.dumps(C, ensure_ascii=False)
    if re.search(r'[\u0591-\u05BD\u05BF-\u05C7]', blob): errors.append('niqqud in text')
    for tag in set(re.findall(r'<[^>]*>', blob)) - {'<b>', '</b>'}: errors.append(f'tag {tag}')
    for s in re.findall(r'"((?:[^"\\]|\\.)*)"', blob):
        if s.count('<b>') != s.count('</b>'): errors.append(f'unbalanced <b>: {s[:80]}')
    longest = sum(len(q['o'][q['a']]) > max(len(o) for i, o in enumerate(q['o']) if i != q['a']) for q in qs)
    pos = [sum(q['a'] == i for q in qs) for i in range(4)]
    tf = [t['a'] for u in C['units'] for t in u['tf']]
    print(f'{len(qs)} questions, answer positions {pos}, correct option is the longest in {longest/len(qs):.0%}; {len(tf)} true/false, {sum(tf)} true')
    return len(qs), len(tf)

def main(roots):
    C = load(); nq, ntf = check(C)
    if errors: sys.exit('\n'.join(errors))
    for root in roots: page(root, C, nq, ntf)

def page(root, C, nq, ntf):
    s = open(os.path.join(root, 'organizational-behavior/index.html'), encoding='utf8').read()
    def r(a, b, n=1):
        nonlocal s
        c = s.count(a)
        if c != n: sys.exit(f'template changed: {c} of {n} matches for {a[:90]!r}')
        s = s.replace(a, b)
    def cut(a, b, new):
        nonlocal s
        i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
    exec(open(os.path.join(HERE, 'page.py'), encoding='utf8').read(), dict(r=r, cut=cut, C=C, nq=nq, ntf=ntf, SLUG=SLUG, CID=CID, NAME=NAME, URL=URL, HERE=HERE, json=json, html=html, os=os, get=lambda: s))
    os.makedirs(os.path.join(root, SLUG, 'a'), exist_ok=True)
    open(os.path.join(root, SLUG, 'index.html'), 'w', encoding='utf8').write(s)
    print(root, len(s.encode()) // 1024, 'KB')

if __name__ == '__main__': main(sys.argv[1:])

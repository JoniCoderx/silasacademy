#!/usr/bin/env python3
"""Builds /jurisprudence/ from the text files in this folder.

Usage: python3 tools/jurisprudence/build.py <site root> [<site root> ...]
The page shell and the course engine come from organizational-behavior/index.html,
so a fix there reaches this course on the next build. Every replacement must match
exactly once; the build stops if the template has changed.
Audio timings come from aud.json (start second of each podcast line).
"""
import json, os, re, sys, random, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import say
SLUG, CID, NAME = 'jurisprudence', 'jurisprudence', 'תורת המשפט'
URL = f'https://silasacademy.com/{SLUG}/'
FIGS = {('n1', 'ארבע החטיבות של הקורס'): 'four', ('n2', 'הנפש והמדינה'): 'plato', ('n4', 'שלושתם בטבלה אחת'): 'social',
        ('n6', 'הארט: מערכת של כללים'): 'hart', ('n10', 'איך פגיעה נעשית תביעה'): 'nbc', ('n14', 'קימליקה: זכויות לקבוצות מיעוט'): 'kym'}
UNITS = 14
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
    B = u['blocks']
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
        elif k not in 'Q+-=DOAK': errors.append(f'{uid}: unknown line {k} {v[:40]}')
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
    return u, {'title': title, 'lines': [{'s': '', 'x': x} for x in say.lines(n)]}

def words(x): return len(re.sub(r'<[^>]+>', '', x).split())

def written(rr, where):
    """O/A/K lines -> [{q, max, model, keys}]: a question with a word limit, a model answer and a checklist."""
    out = []
    for k, v in rr:
        if k == 'O': m, q = v.split('|', 1); out.append({'q': q, 'max': int(m)})
        elif k == 'A': out[-1]['model'] = v
        elif k == 'K': out[-1]['keys'] = v.split('|')
    for q in out:
        if words(q.get('model', '')) > q['max'] or not q.get('model') or not 3 <= len(q.get('keys', [])) <= 6: errors.append(f'{where}: open question {q["q"][:50]}')
    return out

def writing():
    """One case per unit question, and one case per sample exam (x: 1)."""
    out, exams = [], []
    for n in range(1, UNITS + 1):
        uid = f'n{n}'
        for i, q in enumerate(written(rows(f'n{n:02d}.txt'), uid), 1): out.append({'id': f'{uid}-o{i}', 'unit': uid, 'qs': [q]})
    cur = []
    for k, v in rows('exams.txt') + [('#', '')]:
        if k == '#':
            if cur:
                qs = written(cur[1:], cur[0][0])
                if len(qs) != 5: errors.append(f'{cur[0][0]}: {len(qs)} questions')
                out.append({'id': cur[0][0], 'x': 1, 'title': cur[0][1], 'qs': qs}); exams.append({'id': cur[0][0], 'title': cur[0][1], 'note': cur[0][2], 'mc': [], 'tf': [], 'open': cur[0][0]})
            cur = [v.split('|')]
        else: cur.append((k, v))
    return out, exams

def compare():
    c = {'who': [], 'pairs': []}
    for k, v in rows('compare.txt'):
        f = v.split('|')
        if k == '?': c['ask'] = f
        elif k == '#': c['who'].append(f)
        else: c['pairs'].append(f)
        if k == '#' and len(f) != 8 or k == '=' and len(f) != 4: errors.append(f'compare: {v[:50]}')
    return c

def load():
    units, talk = [], {}
    for n in range(1, UNITS + 1):
        u, t = unit(n); units.append(u); talk[u['id']] = t
    p = os.path.join(HERE, 'aud.json')
    aud = json.load(open(p)) if os.path.exists(p) else {}
    for k, a in aud.items():
        if len(a['s']) != len(talk[k]['lines']): errors.append(f'{k}: recording has {len(a["s"])} lines, text has {len(talk[k]["lines"])}')
    open_, exams = writing()
    return dict(units=units, exams=exams, open=open_, talk=talk, aud=aud, cmp=compare())

def check(C):
    qs = [q for u in C['units'] for q in u['mcq']]
    if len({q['q'] for q in qs}) != len(qs): errors.append('repeated question text')
    blob = json.dumps(C, ensure_ascii=False)
    if re.search(r'[\u0591-\u05BD\u05BF-\u05C7]', blob): errors.append('niqqud in text')
    for tag in set(re.findall(r'<[^>]*>', blob)) - {'<b>', '</b>'}: errors.append(f'tag {tag}')
    for s in re.findall(r'"((?:[^"\\]|\\.)*)"', blob):
        if s.count('<b>') != s.count('</b>'): errors.append(f'unbalanced <b>: {s[:80]}')
    longest = sum(len(q['o'][q['a']]) > max(len(o) for i, o in enumerate(q['o']) if i != q['a']) for q in qs)
    pos = [sum(q['a'] == i for q in qs) for i in range(4)]
    tf = [t['a'] for u in C['units'] for t in u['tf']]
    qo = [q['q'] for c in C['open'] for q in c['qs']]
    if len(set(qo)) != len(qo): errors.append('repeated open question')
    print(f'{len(qo)} open questions; {len(qs)} questions, answer positions {pos}, correct option is the longest in {longest/len(qs):.0%}; {len(tf)} true/false, {sum(tf)} true')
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

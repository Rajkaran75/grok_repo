"""Content checks on data/course.json (+ research-cache when present):
 W  each lesson's teaching text (bridge, motivation, intuition, examples, mistakes, formal, cost) has >= 1400 words (finding A3)
 H  every HTML fragment is well-formed (balanced tags, no raw '<' in text, no stray '&')
 S  every cited source exists and carries a version/date stamp and the course-wide CHECKED date (fact audit)
 C  cost section in every lesson from the TARA lesson on; a 'tradeoff' question in every control lesson
 K  crypto practice in code: no ECB, MACs compared with compare_digest not ==, hard-coded keys commented as demo keys
 D  defensive framing: no VIN-like identifiers, no exploit tooling terms, no real-vehicle instructions
 T  TARA spine: lessons' TS lists and tools/tara.py agree both ways; each TS is treated somewhere
 X  no long verbatim runs copied from standards/specifications in research-cache (>= 14 consecutive words), outside quotation marks
Usage: python3 tests/check_content.py [data/course.json]"""
import json, re, sys, html, os, glob
from html.parser import HTMLParser
C = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'data/course.json'))
L = C['lessons']; idx = {l['id']: i for i, l in enumerate(L)}; P = []
def strip(s): return html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))
def teach(l): return ' '.join([l['bridge'], l['motivation'], l['intuition'], l.get('mistakes') or '', l['formal'], l.get('cost') or ''] + [e['title'] + ' ' + e['html'] for e in l['examples']])
# W
wc = {l['id']: len(strip(teach(l)).split()) for l in L}
for k, v in wc.items():
    if v < 1400: P.append(f'W {k}: {v} words (< 1400)')
# H
VOID = {'br', 'hr', 'img', 'input', 'wbr', 'meta', 'link'}
class Bal(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=False); s.stack = []; s.err = []
    def handle_starttag(s, t, a):
        if t not in VOID: s.stack.append(t)
    def handle_endtag(s, t):
        if t in VOID: return
        if not s.stack or s.stack[-1] != t: s.err.append(f'unexpected </{t}> (open: {s.stack[-3:]})')
        else: s.stack.pop()
    def handle_data(s, d):
        if '<' in d or '>' in d.replace('->', ''): s.err.append(f'raw angle bracket in text: {d.strip()[:40]!r}')
def frags(l):
    yield 'bridge', l['bridge']; yield 'motivation', l['motivation']; yield 'intuition', l['intuition']; yield 'formal', l['formal']
    if l.get('cost'): yield 'cost', l['cost']
    if l.get('mistakes'): yield 'mistakes', l['mistakes']
    yield 'unlocks', l.get('unlocksText') or ''
    for e in l['examples']: yield 'example ' + e['title'][:20], e['html']
    for t in l.get('tour') or []: yield 'tour', t
    for c in l['cells']: yield 'cell prompt', c.get('prompt', '') or ''; [None for _ in ()]
    for q in C['questions'][l['id']]:
        yield q['id'] + ' stem', q['stem']
        for o in q.get('options', []): yield q['id'] + ' option', o['text']; yield q['id'] + ' why', o['why']
for l in L:
    for where, h in frags(l):
        b = Bal(); b.feed(h or ''); b.close()
        if b.stack: b.err.append(f'unclosed {b.stack}')
        if re.search(r'&(?![a-zA-Z]+;|#\d+;|#x[0-9a-fA-F]+;)', h or ''): b.err.append('bare & (use &amp;)')
        for e in b.err: P.append(f"H {l['id']} {where}: {e}")
# S
S = C['sources']
if not re.match(r'\d{4}-\d{2}-\d{2}$', C.get('checked', '')): P.append('S course has no CHECKED date stamp')
for l in L:
    for s in l['sources']:
        if s not in S: P.append(f"S {l['id']}: unknown source {s}")
for k, s in S.items():
    if not s.get('ver') or not s.get('url') or not s.get('how'): P.append(f'S source {k} lacks version/url/how-verified')
    if not s.get('facts'): P.append(f'S source {k} lists no verified facts')
# C
ti = idx['tara']; ri = idx['regulations']
for l in L[ti:]:
    if not (l.get('cost') or '').strip(): P.append(f"C {l['id']}: no cost section")
for l in L[ti - 1:ri]:
    if idx[l['id']] >= idx['tara'] - 1 and l['id'] not in ('tara',) and not any(q['kind'] == 'tradeoff' for q in C['questions'][l['id']]):
        if idx[l['id']] > ti: P.append(f"C {l['id']}: no tradeoff question")
# K and D on all code
codes = []
for l in L:
    for c in l['cells']:
        for key in ('code', 'starter', 'solution', 'check'):
            if c.get(key): codes.append((l['id'], c.get('id') or c.get('title'), key, c[key]))
        for i, w in enumerate(c.get('wrong') or []): codes.append((l['id'], c.get('id'), f'wrong{i+1}', w))
for lid, cid, key, src in codes:
    if re.search(r'\bECB\b|modes\.ECB|MODE_ECB', src): P.append(f'K {cid} {key}: ECB mode used')
    if key in ('code', 'solution') and re.search(r'(digest\(\)|tag|mac)\s*==\s*\w*(tag|mac|digest)', src, re.I): P.append(f'K {cid} {key}: MAC/tag compared with ==; use hmac.compare_digest')
    lines = src.split('\n')
    for i, line in enumerate(lines):
        if not re.search(r'\b(KEY|key|secret|SECRET)\s*=\s*(b["\']|bytes\.fromhex|bytes\(\d)', line): continue
        ctx = ' '.join(lines[max(0, i - 1):i + 1])
        if not re.search(r'demo|never use|test key|sandbox', ctx, re.I): P.append(f'K {cid} {key}: hard-coded key without a demo-key comment: {line.strip()[:70]}')
alltext = json.dumps(C)
for m in re.finditer(r'\b[A-HJ-NPR-Z0-9]{17}\b', alltext):
    if re.search(r'\d', m.group(0)) and re.search(r'[A-Z]', m.group(0)): P.append(f'D VIN-like string: {m.group(0)}')
for term in ['shellcode', 'metasploit', 'reverse shell', 'msfvenom', 'exploit code', 'payload generator', 'jailbreak your car', 'on a real vehicle, run', 'ROP chain']:
    if term.lower() in alltext.lower(): P.append(f'D exploit-tooling term present: {term}')
# T
rows = {r['id']: r for r in C['tara']['rows']}
for l in L:
    for ts in l['tara']:
        if ts not in rows: P.append(f"T {l['id']}: unknown {ts}")
        elif l['id'] not in rows[ts]['lessons']: P.append(f"T {l['id']} lists {ts} but tara.py does not list the lesson")
for ts, r in rows.items():
    for lid in r['lessons']:
        if ts not in L[idx[lid]]['tara']: P.append(f'T {ts}: tara.py lists {lid} but the lesson does not list it')
    if not any(idx[x] >= ti for x in r['lessons']): P.append(f'T {ts}: never treated in a control lesson')
# X
cache = os.path.join(os.path.dirname(__file__), '..', 'research-cache')
N = 14
if os.path.isdir(cache):
    def words(t): return re.findall(r"[a-z0-9]+(?:['’][a-z]+)?", t.lower())
    grams = {}
    for f in glob.glob(os.path.join(cache, '*.flat')):
        w = words(open(f, errors='ignore').read())
        for i in range(len(w) - N + 1): grams.setdefault(' '.join(w[i:i + N]), os.path.basename(f))
    for l in L:
        t = re.sub(r'[“"][^”"]{0,400}[”"]', ' ', strip(teach(l)))  # quoted text is allowed (and attributed)
        w = words(t); hits = set()
        for i in range(len(w) - N + 1):
            g = ' '.join(w[i:i + N])
            if g in grams and sum(x.isalpha() for x in g.split()) >= 10: hits.add((grams[g], ' '.join(w[i:i + N])))
        for src, g in sorted(hits)[:3]: P.append(f"X {l['id']}: {N}+ words match {src}: “{g}”")
    print(f'X compared against {len(glob.glob(os.path.join(cache, "*.flat")))} cached source texts ({len(grams)} {N}-grams)')
else:
    print('X skipped: research-cache/ not present (it is kept out of git); run from a checkout that has it')
print(f'W words per lesson: min {min(wc.values())} ({min(wc, key=wc.get)}), median {sorted(wc.values())[len(wc)//2]}, total {sum(wc.values())}')
for p in P: print('FAIL', p)
print(f'{len(P)} content problem(s)')
sys.exit(1 if P else 0)

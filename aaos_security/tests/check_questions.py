"""Question bank checks: schema, counts, answer-position balance, option-length bias, and rationale depth (finding A2):
every wrong MC option has a why of at least 35 words that refers to the option's own content, a concrete misconception
(at least 12 words, never the boilerplate "If true, ..."), and a review link; every numeric question has targeted
feedback (at least 20 words) with a named misconception for at least two likely wrong values, and for "otherwise".
Usage: python3 tests/check_questions.py [data/course.json]"""
import json, sys, statistics, re
C = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'data/course.json'))
P = []; ids = set(); pos = [0, 0, 0, 0]; longest = 0; ratios = []; nmc = 0; shortest = 0
lessons = {l['id']: i for i, l in enumerate(C['lessons'])}
for lid, qs in C['questions'].items():
    if lid not in lessons: P.append(f'{lid}: questions for unknown lesson')
    if len(qs) < 6: P.append(f'{lid}: only {len(qs)} questions (need ≥6)')
    types = {q['type'] for q in qs}
    if types != {'mc', 'numeric'}: P.append(f'{lid}: needs both MC and numeric questions, has {types}')
    for q in qs:
        if q['id'] in ids: P.append(f"duplicate question id {q['id']}")
        ids.add(q['id'])
        if not q.get('stem', '').strip(): P.append(f"{q['id']}: empty stem")
        if q['type'] == 'mc':
            nmc += 1; o = q['options']
            if len(o) != 4: P.append(f"{q['id']}: {len(o)} options")
            c = [i for i, x in enumerate(o) if x['correct']]
            if len(c) != 1: P.append(f"{q['id']}: {len(c)} correct options"); continue
            pos[c[0]] += 1
            for x in o:
                if not x.get('why'): P.append(f"{q['id']}: option without why")
                if not x['correct']:
                    r = x.get('review') or {}
                    if r.get('lesson') not in lessons or lessons[r['lesson']] > lessons[lid]: P.append(f"{q['id']}: review link to {r.get('lesson')} is not this or an earlier lesson")
            L = [len(x['text']) for x in o]; cl = L[c[0]]
            if cl == max(L) and L.count(cl) == 1: longest += 1
            if cl == min(L) and L.count(cl) == 1: shortest += 1
            others = [l for i, l in enumerate(L) if i != c[0]]
            ratios.append(cl / statistics.mean(others))
            if len({x['text'] for x in o}) != 4: P.append(f"{q['id']}: duplicate option text")
        else:
            if not isinstance(q.get('answer'), (int, float)): P.append(f"{q['id']}: numeric answer missing")
            if not q.get('wrong'): P.append(f"{q['id']}: numeric question without targeted wrong-value feedback")
share = longest / max(1, nmc); med = statistics.median(ratios)
print(f'{sum(len(v) for v in C["questions"].values())} questions ({nmc} MC); correct positions A-D {pos}; correct option is the unique longest in {longest}/{nmc} = {share:.0%}, unique shortest in {shortest}/{nmc}; median length ratio correct/mean(wrong) = {med:.2f}')
if max(pos) - min(pos) > max(2, nmc // 20): P.append(f'answer positions unbalanced: {pos}')
if share > 0.30: P.append(f'length bias: correct option is the longest in {share:.0%} of MC questions (limit 30%)')
if shortest / max(1, nmc) > 0.30: P.append(f'length bias: correct option is the shortest in {shortest}/{nmc} (limit 30%)')
if med > 1.20: P.append(f'length bias: median ratio {med:.2f} (limit 1.20)')

STOP = set('the a an and or of to in on for with that this is are be it its as by at from not no but can does do than then them they their there which what when who how why into only more most also each every any all one two three'.split())
def words(t): return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", re.sub(r'<[^>]+>', ' ', t or ''))
def content(t): return {w.lower().strip("'’")[:5] for w in words(t) if len(w) >= 4 and w.lower() not in STOP}  # 5-letter stems
BOILER = re.compile(r'^\s*(if (true|that)\b|the misconception\b)', re.I)
shallow = []
for lid, qs in C['questions'].items():
    for q in qs:
        if q['type'] == 'mc':
            for k, x in enumerate(q['options']):
                if x['correct']: continue
                tag = f"{q['id']} option {chr(65 + k)}"
                if len(words(x.get('why'))) < 35: shallow.append(f"{tag}: why-wrong has {len(words(x.get('why')))} words (need ≥35)")
                m = x.get('mis') or ''
                if BOILER.match(m): shallow.append(f"{tag}: boilerplate misconception")
                elif len(words(m)) < 12: shallow.append(f"{tag}: misconception has {len(words(m))} words (need ≥12)")
                if not (content(x['text']) & content((x.get('why') or '') + ' ' + m)): shallow.append(f"{tag}: rationale never refers to the option's own content")
                if not (x.get('review') or {}).get('lesson'): shallow.append(f"{tag}: no review link")
        else:
            if len(q.get('wrong') or []) < 2: shallow.append(f"{q['id']}: needs targeted feedback for at least 2 likely wrong values")
            for w in (q.get('wrong') or []) + [dict(q['otherwise'], value='otherwise')]:
                tag = f"{q['id']} value {w['value']}"
                if len(words(w.get('feedback'))) < (20 if w['value'] != 'otherwise' else 15): shallow.append(f"{tag}: feedback has {len(words(w.get('feedback')))} words")
                if len(words(w.get('mis'))) < 10 or BOILER.match(w.get('mis') or ''): shallow.append(f"{tag}: needs a named misconception (≥10 words)")
for lid, qs in C['questions'].items():
    for q in qs:
        if q['type'] == 'numeric':
            tol = q['tol'] * max(1, abs(q['answer']))
            for w in q.get('wrong') or []:
                if abs(w['value'] - q['answer']) <= tol: shallow.append(f"{q['id']}: targeted wrong value {w['value']} is within tolerance of the answer")
# finding A9: numeric feedback for a wrong answer must never reveal the answer
import math
def answer_forms(a):
    f = set()
    if float(a).is_integer():
        n = int(a)
        if abs(n) >= 10: f |= {str(n), f'{n:,}', f'{n:,}'.replace(',', ' '), f'{n:,}'.replace(',', '\u202f')}
    else:
        for d in range(1, 4):
            t = f'{a:.{d}f}'.rstrip('0').rstrip('.')
            if len(t.replace('.', '').lstrip('0')) >= 2: f.add(t)
        m, e = f'{a:.2e}'.split('e')
        if abs(int(e)) >= 3: f |= {f'{m} × 10<sup>{int(e)}</sup>', f'{m}e{int(e)}'}
    return f
leaks = []
for lid, qs in C['questions'].items():
    for q in qs:
        if q['type'] != 'numeric': continue
        forms = answer_forms(q['answer'])
        for w in (q.get('wrong') or []) + [dict(q['otherwise'], value='otherwise')]:
            text = re.sub(r'<(?!/?sup)[^>]+>', ' ', (w.get('feedback') or '') + ' ' + (w.get('mis') or ''))
            for fm in forms:
                if re.search(r'(?<![\d.,])' + re.escape(fm) + r'(?![\d]|[.,]\d)', text): leaks.append(f"{q['id']} value {w['value']}: feedback reveals the answer ({fm})")
print(f'answer leaks in numeric feedback: {len(leaks)}')
shallow += leaks
# finding A21: a numeric question that only asks to recall a fact (a version, a date, a count from a source) is tagged 'recall', not 'computational'
RECALL = re.compile(r"(which (android )?version|how many vehicles|at least how many bytes|how many access modes|in which year)", re.I)
mistag = [f"{q['id']}: recall question tagged computational" for qs in C['questions'].values() for q in qs if q.get('type') == 'numeric' and q.get('kind') == 'computational' and RECALL.search(re.sub(r'<[^>]+>', ' ', q['stem']))]
print(f'recall questions tagged computational: {len(mistag)}')
shallow += mistag
print(f'rationale depth: {len(shallow)} problem(s)')
P += shallow
for p in P: print('FAIL', p)
sys.exit(1 if P else 0)

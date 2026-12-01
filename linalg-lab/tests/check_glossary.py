"""No-topic-jump check.  For every lesson L (in teaching order) and every glossary term T introduced in a
LATER lesson, T must not appear in L's rendered prose, its Python code, or its question text/rationales.
Forward-looking parts (.fwd: 'What this unlocks', 'Looking ahead', pager) are excluded by design.
Also checks every term's intro lesson actually mentions the term.
Usage: python3 tests/check_glossary.py lesson_text.json
"""
import json, re, sys, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..')
G = json.load(open(os.path.join(root, 'data', 'glossary.json')))
Q = json.load(open(os.path.join(root, 'data', 'questions.json')))
D = json.load(open(sys.argv[1]))
order = sorted(D, key=lambda k: D[k]['index']); idx = {k: i for i, k in enumerate(order)}
def qtext(lesson):
    parts = []
    for q in Q.get(lesson, []):
        parts.append(q['q'])
        for o in q.get('options', []): parts += [o['text'], o['why'], o.get('misconception', ''), (o.get('review') or {}).get('pointer', '')]
        for w in q.get('wrong', []): parts += [w['label'], w['feedback'], w['review']['pointer']]
        if q.get('otherwise'): parts += [q['otherwise']['feedback'], q['otherwise']['review']['pointer']]
        if q['type'] == 'numeric': parts.append(q['why'])
    return '\n'.join(parts)
viol = []; missing = []
for t in G:
    assert t['intro'] in idx, t
    ti = idx[t['intro']]
    txt_re = [re.compile(p, re.I) for p in t['text']]; code_re = [re.compile(p) for p in t['code']]
    intro_src = D[t['intro']]['prose'] + qtext(t['intro'])
    if txt_re and not any(r.search(intro_src) for r in txt_re): missing.append(t['term'])
    for L in order[:ti]:
        for where, src, rs in (('prose', D[L]['prose'], txt_re), ('questions', qtext(L), txt_re), ('code', D[L]['code'], code_re)):
            for r in rs:
                m = r.search(src)
                if m:
                    ctx = src[max(0, m.start() - 50): m.end() + 50].replace('\n', ' ')
                    viol.append((L, t['term'], t['intro'], where, ctx))
                    break
for v in viol: print(f'VIOLATION  {v[0]:<16} uses “{v[1]}” (introduced in {v[2]}) in {v[3]}: …{v[4]}…')
for m in missing: print('NOT INTRODUCED: intro lesson never mentions', m)
print(f'glossary terms: {len(G)}; lessons: {len(order)}; violations: {len(viol)}; intro-missing: {len(missing)}')
sys.exit(1 if viol or missing else 0)

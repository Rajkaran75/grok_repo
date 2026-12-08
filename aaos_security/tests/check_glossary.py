"""Glossary forward-use checker (source level).
Fails if a lesson's learner-facing text uses a glossary term that is only defined in a LATER lesson.
Exempt: the 'unlocks' look-ahead section and '.ahead' boxes (both are labelled as looking ahead in the UI).
Also fails if a term is used in its own lesson before the sentence that defines it (bridge/motivation before intuition).
Usage: python3 tests/check_glossary.py [data/course.json] [--rendered dump.json]
  --rendered: check the text as the browser renders it (dump_text.mjs), which includes simulator text and answer feedback."""
import json, re, sys, html
args = [a for a in sys.argv[1:]]
RENDERED = None
if '--rendered' in args:
    i = args.index('--rendered'); RENDERED = json.load(open(args[i + 1])); del args[i:i + 2]
C = json.load(open(args[0] if args else 'data/course.json'))
L = C['lessons']; idx = {l['id']: i for i, l in enumerate(L)}
def strip(s): return html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))
def lesson_text(l):
    if RENDERED is not None: return RENDERED[l['id']]
    parts = [l['title'], l['summary'], l['bridge'], l['motivation'], l['intuition'], ' '.join(l.get('tour') or []), l.get('selfcheck') or '',
             l.get('mistakes') or '', l['formal'], l.get('cost') or '']
    parts += [e['title'] + ' ' + e['html'] for e in l['examples']]
    for c in l['cells']:
        parts += [c.get('title', ''), c.get('prompt', ''), ' '.join(c.get('hints') or []), c.get('predict', '') or '']
    for q in C['questions'].get(l['id'], []) if isinstance(C['questions'], dict) else [q for q in C['questions'] if q.get('lesson') == l['id']]:
        parts.append(q['stem'])
        for o in q.get('options', []): parts += [o['text'], o.get('why', ''), o.get('mis', '')]
        parts += [q.get('why', '')] + [w.get('feedback', '') if isinstance(w, dict) else '' for w in q.get('wrong', [])]
        if isinstance(q.get('otherwise'), dict): parts.append(q['otherwise'].get('feedback', ''))
    return strip(' '.join(p for p in parts if isinstance(p, str)))
problems = []
for g in C['glossary']:
    gi = idx[g['lesson']]; rx = re.compile(g['pattern'], re.I)
    for i in range(gi):
        m = rx.search(lesson_text(L[i]))
        if m:
            t = lesson_text(L[i]); a = max(0, m.start() - 60)
            problems.append(f"{L[i]['id']} (lesson {i+1}) uses '{g['term']}' (defined in lesson {gi+1} {g['lesson']}): …{t[a:m.end()+40].strip()}…")
for p in problems: print(p)
print(f"{len(problems)} forward use(s) of {len(C['glossary'])} terms")
sys.exit(1 if problems else 0)

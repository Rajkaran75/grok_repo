"""Validate the course content and emit data/course.js (+ data/course.json for tests) and RESEARCH.md.
Run: python3 tools/build.py   (exit code 1 and a list of problems if anything is wrong)"""
import json, os, re, sys, html, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from sources import S, CHECKED
import tara as T
PARTS = [
 dict(id='p1', title='Part 1 · Foundations', blurb='Why the head unit matters, the security vocabulary, the car\'s network, the AAOS stack, and the threat analysis that the rest of the course treats.'),
 dict(id='p2', title='Part 2 · Platform controls', blurb='Sandbox and permissions, Binder, vehicle properties, SELinux and hardening: limiting what software on the head unit can do.'),
 dict(id='p3', title='Part 3 · Trust anchors & data', blurb='Hardware root of trust, verified boot, hardware-backed keys, encryption and multiple users, and physical and diagnostic access.'),
 dict(id='p4', title='Part 4 · Connectivity & vehicle network', blurb='Wireless attack surface, the CAN gateway, authenticated CAN messages, the hypervisor boundary, and secure updates.'),
 dict(id='p5', title='Part 5 · Operations & governance', blurb='Supply chain and development, privacy, vulnerability management, detection and response, usable security, regulation, and the capstone.'),
]
RAT = {}
for _f in sorted(os.listdir(HERE)):
    if _f.startswith('rat_') and _f.endswith('.py'):
        _m = importlib.import_module(_f[:-3])
        for _k in _m.RAT:
            if _k in RAT: print(f'duplicate rationale overlay for {_k}'); sys.exit(1)
        RAT.update(_m.RAT)
MODS = ['p1a', 'p1b', 'p1c', 'p1d', 'p2a', 'p2b', 'p2c', 'p3a', 'p3b', 'p3c', 'p3d', 'p4a', 'p4b', 'p4c', 'p5a', 'p5b', 'p5c', 'p5d']
SECTION_KEYS = ['bridge', 'motivation', 'intuition', 'example', 'formal', 'cost', 'python', 'check', 'unlocks']
CONTROL_FROM = 6   # 0-based index of the first control lesson (lesson 7, sandbox); lesson 6 (tara) also needs a cost section
problems = []
def bad(msg): problems.append(msg)
warnings = []
def warn(msg): warnings.append(msg)
STRICT_RAT = True  # finding A2 complete: boilerplate and missing numeric misconceptions fail the build
def strip(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()

lessons = []
for m in MODS:
    try: mod = importlib.import_module(m)
    except ModuleNotFoundError: continue
    lessons += mod.L
# depth overlays (findings A3, A5) live in tools/deep_*.py: DEEP = {lesson_id: {section: extra html, 'examples': [(title, html)], ...}}
DEEP = {}
for _f in sorted(os.listdir(HERE)):
    if _f.startswith('deep_') and _f.endswith('.py'):
        _m = importlib.import_module(_f[:-3])
        for _k in _m.DEEP:
            if _k in DEEP: print(f'duplicate depth overlay for {_k}'); sys.exit(1)
        DEEP.update(_m.DEEP)
for l in lessons:
    dd = DEEP.get(l['id'])
    if not dd: continue
    for key in ('motivation', 'intuition', 'formal', 'cost'):
        if dd.get(key): l[key] = l[key] + '\n' + dd[key].strip()
    if dd.get('intuition_before'): l['intuition'] = dd['intuition_before'].strip() + '\n' + l['intuition']
    if dd.get('mistakes'): l['mistakes'] = (l.get('mistakes') or '') + ' ' + dd['mistakes'].strip()
    l['examples'] = list(l['examples']) + list(dd.get('examples', []))
    for key in ('sources', 'widgets', 'tour'):
        if dd.get(key): l[key] = list(l.get(key) or []) + [x for x in dd[key] if x not in (l.get(key) or [])]
    if dd.get('questions'): l['questions'] = list(l['questions']) + list(dd['questions'])
    if dd.get('cells'): l['cells'] = list(l['cells']) + list(dd['cells'])
ids = [l['id'] for l in lessons]
idx = {k: i for i, k in enumerate(ids)}
if len(set(ids)) != len(ids): bad('duplicate lesson ids')
widget_src = ''.join(open(os.path.join(ROOT, 'js', f)).read() for f in os.listdir(os.path.join(ROOT, 'js')) if f.startswith('widgets'))
TSd = {r['id']: r for r in T.rows()}

def section_text(l, key):
    if key == 'intuition': return strip(l['intuition'] + ' ' + ' '.join(l.get('tour', [])) + ' ' + (l.get('selfcheck') or ''))
    if key == 'example': return strip(' '.join(t + ' ' + h for t, h in l['examples']) + ' ' + (l.get('mistakes') or ''))
    if key == 'python': return strip(' '.join((c.get('title', '') + ' ' + (c.get('prompt') or '') + ' ' + (c.get('predict') or '')) for c in l['cells']))
    if key == 'unlocks': return strip(l.get('unlocksText', '') + ' ' + (l.get('ahead') or ''))
    if key == 'check': return ''
    return strip(l.get(key) or '')

def check_review(l, r, where):
    lesson, sec, find = r
    if lesson not in idx: return bad(f'{where}: review lesson {lesson} unknown')
    if idx[lesson] > idx[l['id']]: bad(f'{where}: review points forward to {lesson}')
    if sec not in SECTION_KEYS: return bad(f'{where}: review section {sec} unknown')
    if sec == 'cost' and not lessons[idx[lesson]].get('cost'): return bad(f'{where}: {lesson} has no cost section')
    t = section_text(lessons[idx[lesson]], sec).lower(); f = strip(find).lower()
    if f not in t: bad(f'{where}: review find text "{find}" not in {lesson}/{sec}')

REQ = ['id', 'part', 'title', 'summary', 'prereqs', 'tara', 'sources', 'widgets', 'bridge', 'motivation', 'intuition', 'tour', 'selfcheck', 'examples', 'mistakes', 'formal', 'cells', 'questions', 'unlocksText']
out_lessons, questions, mc_pos = [], {}, [0, 0, 0, 0]
mc_counter = 0
for i, l in enumerate(lessons):
    L = l['id']
    for k in REQ:
        if k not in l or l[k] in (None, '') and k not in ('tara',): bad(f'{L}: missing {k}')
    if l['part'] not in [p['id'] for p in PARTS]: bad(f'{L}: unknown part')
    for p in l['prereqs']:
        if p not in idx or idx[p] >= i: bad(f'{L}: prerequisite {p} is not an earlier lesson')
    if i > 0 and not l['prereqs']: bad(f'{L}: no prerequisites')
    for s in l['sources']:
        if s not in S: bad(f'{L}: unknown source {s}')
    for w in l['widgets']:
        if f'W.{w} =' not in widget_src: bad(f'{L}: widget {w} not defined')
    if not l['widgets']: bad(f'{L}: no interactive widget')
    for ts in l['tara']:
        if ts not in TSd: bad(f'{L}: unknown TS {ts}')
        elif L not in TSd[ts]['lessons']: bad(f'{L}: lists {ts} but tara.py does not list {L} for it')
    if CONTROL_FROM <= i < idx.get('regulations', 10**6) and not l['tara']: bad(f'{L}: control lesson must start from a TARA threat scenario')
    if i >= idx.get('tara', 5) and not l.get('cost'): bad(f'{L}: lesson needs a "cost to features & UX" section')
    if len(l['examples']) < 2: bad(f'{L}: needs at least 2 worked examples')
    exs = [c for c in l['cells'] if 'check' in c]
    if not exs: bad(f'{L}: needs at least one checked Python exercise')
    for c in exs:
        if len(c['hints']) < 3: bad(f'{L}/{c["id"]}: needs 3 hints')
        if len(c['wrong']) < 2: bad(f'{L}/{c["id"]}: needs at least 2 wrong variants')
        check_review(l, c['review'], f'{L}/{c["id"]}')
    qs = l['questions']
    if len(qs) < 6: bad(f'{L}: only {len(qs)} questions (need 6)')
    kinds = {q['kind'] for q in qs}
    if not any(q['type'] == 'numeric' for q in qs): bad(f'{L}: needs a numeric question')
    if not ({'conceptual'} & kinds): bad(f'{L}: needs a conceptual question')
    if CONTROL_FROM - 1 <= i and 'tradeoff' not in kinds and l['id'] not in ('regulations',): bad(f'{L}: control lesson needs a tradeoff question')
    qids = set()
    qout = []
    # deep rationales (finding A2) live in tools/rat_*.py, keyed by question id; they replace the inline why/misconception
    for q in qs:
        r = RAT.get(q['id'])
        if r is None: continue
        if q['type'] == 'mc':
            if len(r) != 3: bad(f"{L}/{q['id']}: rationale overlay needs 3 entries"); continue
            q['wrong'] = [(w[0], r[k][0], r[k][1], r[k][2] if len(r[k]) > 2 else w[3]) for k, w in enumerate(q['wrong'])]
        else:
            orig = {w[0]: w for w in q['wrong']}
            missing = [v for v in orig if v not in r['wrong']]
            if missing: bad(f"{L}/{q['id']}: overlay drops wrong values {missing}")
            nw = []
            for v, e in r['wrong'].items():
                # a new value without its own link reuses the question's 'otherwise' review link
                rev = e[2] if len(e) > 2 else (orig[v][2] if v in orig else q['otherwise'][1])
                nw.append((v, e[0], rev, e[1]))
            q['wrong'] = nw
            o = r.get('otherwise')
            if o: q['otherwise'] = (o[0], o[2] if len(o) > 2 else q['otherwise'][1], o[1])
    for qi, q in enumerate(qs):
        where = f'{L}/{q["id"]}'
        if q['id'] in qids: bad(f'{where}: duplicate id')
        qids.add(q['id'])
        if q['type'] == 'mc':
            if len(q['wrong']) != 3: bad(f'{where}: needs exactly 3 wrong options')
            for w in q['wrong']:
                if len(w) != 4 or not all(w[:3]): bad(f'{where}: wrong option needs text, why, misconception, review'); continue
                if re.match(r'\s*If (true|that)\b', w[2]): (bad if STRICT_RAT else warn)(f'{where}: boilerplate misconception ("If true, ..."); name the belief instead')
                check_review(l, w[3], where)
            pos = (mc_counter * 3 + i) % 4; mc_counter += 1; mc_pos[pos] += 1
            opts = [dict(text=w[0], correct=False, why=w[1], mis=w[2], review=dict(lesson=w[3][0], section=w[3][1], find=w[3][2])) for w in q['wrong']]
            opts.insert(pos, dict(text=q['correct'][0], correct=True, why=q['correct'][1]))
            qout.append(dict(id=q['id'], type='mc', kind=q['kind'], stem=q['stem'], options=opts))
        else:
            for w in q['wrong']:
                if len(w) < 4 or not w[3]: (bad if STRICT_RAT else warn)(f'{where}: numeric wrong value {w[0]} needs a misconception')
                check_review(l, w[2], where)
                if abs(w[0] - q['answer']) <= q['tol'] * max(1, abs(q['answer'])): bad(f'{where}: wrong value {w[0]} is within tolerance of the answer')
            check_review(l, q['otherwise'][1], where)
            qout.append(dict(id=q['id'], type='numeric', kind=q['kind'], stem=q['stem'], answer=q['answer'], tol=q['tol'], unit=q['unit'], placeholder=q['placeholder'], why=q['why'],
                             wrong=[dict(value=w[0], feedback=w[1], mis=(w[3] if len(w) > 3 else ''), review=dict(lesson=w[2][0], section=w[2][1], find=w[2][2])) for w in q['wrong']],
                             otherwise=dict(feedback=q['otherwise'][0], mis=(q['otherwise'][2] if len(q['otherwise']) > 2 else ''), review=dict(lesson=q['otherwise'][1][0], section=q['otherwise'][1][1], find=q['otherwise'][1][2]))))
    questions[L] = qout
    cells = []
    for c in l['cells']:
        if 'check' in c:
            cells.append(dict(id=c['id'], title=c['title'], prompt=c['prompt'], starter=c['starter'], solution=c['solution'], check=c['check'], hints=c['hints'],
                              review=dict(lesson=c['review'][0], section=c['review'][1], find=c['review'][2]), success=c['success'], wrong=c['wrong']))
        else: cells.append(c)
    o = {k: l.get(k) for k in ['id', 'part', 'title', 'summary', 'prereqs', 'tara', 'sources', 'widgets', 'bridge', 'motivation', 'intuition', 'tour', 'selfcheck', 'mistakes', 'formal', 'cost', 'unlocksText', 'ahead']}
    o['examples'] = [dict(title=t, html=h) for t, h in l['examples']]
    o['cells'] = cells
    o['unlocks'] = [x['id'] for x in lessons if L in x['prereqs']]
    out_lessons.append(o)

# TARA spine: every TS's lessons exist and list it; capstone exists
for ts, r in TSd.items():
    for ln in r['lessons']:
        if ln not in idx: bad(f'{ts}: lesson {ln} unknown')
        elif ts not in lessons[idx[ln]]['tara']: bad(f'{ts}: tara.py says {ln} treats it but the lesson does not list it')
if lessons and lessons[-1]['id'] == 'capstone' and len(lessons) != 28: bad(f'expected 28 lessons, have {len(lessons)}')

# glossary
import glossary as G
gl = []
for term, lesson, pat, df in G.TERMS:
    if lesson not in idx: bad(f'glossary {term}: unknown lesson {lesson}'); continue
    gl.append(dict(term=term, lesson=lesson, pattern=pat, def_=df))
    deftext = strip(' '.join([lessons[idx[lesson]][k] or '' for k in ('bridge', 'motivation', 'intuition', 'formal', 'cost')] + [h for _, h in lessons[idx[lesson]]['examples']]))
    if not re.search(pat, deftext, re.I):
        bad(f'glossary {term}: pattern not found in its defining lesson {lesson}')

if warnings: print(f"{len(warnings)} rationale warning(s) (A2 not complete yet)")
if problems:
    print('\n'.join(problems)); print(f'{len(problems)} problem(s)'); sys.exit(1)

course = dict(parts=PARTS, lessons=out_lessons, questions=questions,
              glossary=[dict(term=g['term'], lesson=g['lesson'], def_=g['def_']) for g in gl],
              tara=dict(item=T.ITEM, assets=T.ASSETS, rows=T.rows()),
              sources={k: dict(t=v['t'], pub=v['pub'], ver=v['ver'], url=v['url'], how=v['how'], facts=v['facts']) for k, v in S.items()}, checked=CHECKED)
js_course = json.loads(json.dumps(course))
for l in js_course['lessons']:
    for c in l['cells']: c.pop('wrong', None)
for g in js_course['glossary']: g['def'] = g.pop('def_')
os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
from emit import emit
emit(os.path.join(ROOT, 'data', 'course.js'), '/* Generated by tools/build.py from tools/p*.py, tools/tara.py, tools/glossary.py and tools/sources.py. Do not edit by hand. */\n'
     + 'window.AL = window.AL || {}; window.AL.COURSE = ' + json.dumps(js_course, ensure_ascii=False, separators=(',', ':')) + ';\n')
course['glossary'] = gl
emit(os.path.join(ROOT, 'data', 'course.json'), json.dumps(course, ensure_ascii=False, indent=0))
nq = sum(len(v) for v in questions.values()); ncell = sum(len(l['cells']) for l in out_lessons)
print(f'OK: {len(out_lessons)} lessons, {nq} questions, {ncell} Python cells, {len(gl)} glossary terms; MC correct positions A-D = {mc_pos}')

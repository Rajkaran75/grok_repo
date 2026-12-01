"""Question-bank checks (data/questions.json):
 - every lesson has >= 3 questions mixing conceptual and computational items
 - MC: exactly one correct option, >= 3 distractors; every option has a 'why'; every distractor has a
   misconception that states its implication ('If true, ...') and a review link
 - no generic or duplicated rationales anywhere in the bank
 - every review link is '#/lesson/<id>/<section>' with an existing lesson + section, and never points forward
 - numeric items: answer re-verified with numpy, every anticipated wrong result differs from the answer and
   has targeted feedback + review link; computational MC items carry a numpy verification
"""
import json, os, re, sys, numpy as np
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
Q = json.load(open(os.path.join(root, 'data', 'questions.json')))
ORDER = list(json.load(open(os.path.join(root, 'data', 'curriculum.json'))).keys())
idx = {k: i for i, k in enumerate(ORDER)}
SECTIONS = {'bridge', 'motivation', 'intuition', 'example', 'formal', 'python', 'quiz', 'unlocks'}
GENERIC = re.compile(r'^\s*(incorrect|wrong|no|not quite|try again|nope)[.!]?\s*$|try again', re.I)
errs = []; texts = {}; n_q = n_opt = n_wrong = n_num = n_links = 0
def text_ok(t, where, minlen=40):
    if not isinstance(t, str) or len(t.strip()) < minlen: errs.append(f'{where}: rationale missing/too short: {t!r}')
    elif GENERIC.search(t): errs.append(f'{where}: generic rationale: {t!r}')
    else:
        if t in texts: errs.append(f'{where}: duplicated rationale (also in {texts[t]}): {t[:60]!r}')
        texts[t] = where
def link_ok(r, lesson, where):
    global n_links
    n_links += 1
    m = re.fullmatch(r'#/lesson/([a-z-]+)/([a-z]+)', r.get('href', ''))
    if not m: return errs.append(f'{where}: bad review href {r}')
    lid, sec = m.groups()
    if lid not in idx: errs.append(f'{where}: review link to unknown lesson {lid}')
    elif idx[lid] > idx[lesson]: errs.append(f'{where}: review link points FORWARD to {lid}')
    if sec not in SECTIONS: errs.append(f'{where}: unknown section {sec}')
    if not r.get('pointer', '').lower().startswith('study this in more detail'): errs.append(f'{where}: pointer must start with “Study this in more detail”: {r.get("pointer")!r}')
for lesson in ORDER:
    qs = Q.get(lesson, [])
    if len(qs) < 3: errs.append(f'{lesson}: only {len(qs)} questions')
    kinds = {q['kind'] for q in qs}
    if kinds != {'conceptual', 'computational'}: errs.append(f'{lesson}: kinds not mixed: {kinds}')
    for q in qs:
        n_q += 1; w = q['id']
        if q['type'] == 'mc':
            corr = [o for o in q['options'] if o['correct']]
            if len(corr) != 1: errs.append(f'{w}: {len(corr)} correct options')
            if len(q['options']) - len(corr) < 3: errs.append(f'{w}: fewer than 3 distractors')
            if len({o['text'] for o in q['options']}) != len(q['options']): errs.append(f'{w}: duplicate option text')
            for k, o in enumerate(q['options']):
                n_opt += 1; text_ok(o['why'], f'{w}/opt{k}/why', 25)
                if not o['correct']:
                    n_wrong += 1
                    mis = o.get('misconception', '')
                    text_ok(mis, f'{w}/opt{k}/misconception')
                    if 'if true' not in mis.lower(): errs.append(f'{w}/opt{k}: misconception lacks the “If true, …” implication')
                    if not o.get('review'): errs.append(f'{w}/opt{k}: no review link')
                    else: link_ok(o['review'], lesson, f'{w}/opt{k}')
            if q['kind'] == 'computational' and not q.get('verify'): errs.append(f'{w}: computational MC without numpy verification')
            if q.get('verify'): exec(q['verify'], {'np': np})
        else:
            n_num += 1
            ns = {'np': np}; exec(q['verify'], ns)
            if not np.allclose(np.real(np.atleast_1d(ns['ans'])).astype(float), q['answer'], atol=q['tol']): errs.append(f'{w}: answer does not match numpy')
            text_ok(q['why'], f'{w}/why', 20)
            if len(q['wrong']) < 2: errs.append(f'{w}: fewer than 2 anticipated wrong results')
            for k, x in enumerate(q['wrong']):
                if len(x['value']) == len(q['answer']) and np.allclose(x['value'], q['answer'], atol=q['tol']): errs.append(f'{w}: wrong value {k} equals the answer')
                text_ok(x['feedback'], f'{w}/wrong{k}', 30); link_ok(x['review'], lesson, f'{w}/wrong{k}')
            text_ok(q['otherwise']['feedback'], f'{w}/otherwise', 30); link_ok(q['otherwise']['review'], lesson, f'{w}/otherwise')
for e in errs: print('FAIL', e)
print(f'questions: {n_q} ({n_num} numeric) in {len(ORDER)} lessons; options: {n_opt} ({n_wrong} distractors); review links: {n_links}; unique rationales: {len(texts)}; failures: {len(errs)}')
sys.exit(1 if errs else 0)

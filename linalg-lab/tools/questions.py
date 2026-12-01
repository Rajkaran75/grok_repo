"""Builds data/questions.json from tools/questions_*.py and verifies every computational answer with numpy.
Question schema (per lesson id -> list):
  MC:      {id, type:'mc', kind:'conceptual'|'computational', q, options:[{text, correct, why, misconception?, review?:{href,label,pointer}}], verify?}
  numeric: {id, type:'numeric', kind:'computational', q, answer:[numbers], tol, why, verify, wrong:[{value:[...], label, feedback, review}], otherwise:{feedback, review}}
"""
import json, os, glob, numpy as np
Q = {}
def R(lesson, section='formal', pointer=''):
    return {'href': f'#/lesson/{lesson}/{section}', 'lesson': lesson, 'section': section, 'pointer': pointer}
def ok(text, why):
    return {'text': text, 'correct': True, 'why': why}
def no(text, why, misconception, review):
    return {'text': text, 'correct': False, 'why': why, 'misconception': misconception, 'review': review}
def mc(lesson, qid, kind, q, options, verify=None):
    Q.setdefault(lesson, []).append({'id': f'{lesson}-{qid}', 'type': 'mc', 'kind': kind, 'q': q, 'options': options, **({'verify': verify} if verify else {})})
def num(lesson, qid, q, answer, why, verify, wrong, otherwise, tol=1e-2):
    Q.setdefault(lesson, []).append({'id': f'{lesson}-{qid}', 'type': 'numeric', 'kind': 'computational', 'q': q, 'answer': answer, 'tol': tol, 'why': why, 'verify': verify, 'wrong': wrong, 'otherwise': otherwise})
def wr(value, label, feedback, review):
    return {'value': value, 'label': label, 'feedback': feedback, 'review': review}
def main():
    here = os.path.dirname(os.path.abspath(__file__))
    g = dict(R=R, ok=ok, no=no, mc=mc, num=num, wr=wr)
    for f in sorted(glob.glob(os.path.join(here, 'questions_*.py'))):
        exec(open(f).read(), g)
    for lesson, qs in Q.items():
        for q in qs:
            if q.get('verify'):
                ns = {'np': np}; exec(q['verify'], ns)
                if q['type'] == 'numeric':
                    assert np.allclose(np.atleast_1d(ns['ans']), q['answer'], atol=q['tol']), (q['id'], ns['ans'], q['answer'])
    out = os.path.join(here, '..', 'data', 'questions.json')
    json.dump(Q, open(out, 'w'), indent=1, ensure_ascii=False)
    pub = {l: [{k: v for k, v in q.items() if k != 'verify'} for q in qs] for l, qs in Q.items()}
    open(out[:-5] + '.js', 'w').write('window.LA_QUESTIONS = ' + json.dumps(pub, ensure_ascii=False) + ';\n')
    print('questions.json:', sum(len(v) for v in Q.values()), 'questions in', len(Q), 'lessons; computational answers verified')
if __name__ == '__main__': main()

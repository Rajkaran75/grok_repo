"""Runs every Python cell natively (CPython; Pyodide parity is checked in python_cells.mjs):
 - demos run without error (lesson's demos share one namespace, in order, as in the page)
 - exercise: solution + check passes; starter + check fails; each wrong variant + check fails with a LabCheck message
Usage: python3 tests/check_exercises.py [data/course.json]"""
import json, sys, io, contextlib, traceback
C = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'data/course.json'))
PRELUDE = '''
class LabCheck(Exception):
    pass
def expect(cond, msg):
    if not cond:
        raise LabCheck(msg)

import ast as _ast
def uses_call(name, src=None):
    """True if the learner's code really calls `name` (as f(...) or x.f(...)); comments and strings do not count."""
    try:
        tree = _ast.parse(src if src is not None else _src)
    except SyntaxError:
        return False
    for n in _ast.walk(tree):
        if isinstance(n, _ast.Call):
            f = n.func
            if (isinstance(f, _ast.Name) and f.id == name) or (isinstance(f, _ast.Attribute) and f.attr == name):
                return True
    return False
'''
def run(src, check=None, ns=None):
    if ns is None:
        ns = {}; exec(PRELUDE, ns); ns['_src'] = src
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(src, '<code>', 'exec'), ns)
            if check is not None:
                cns = dict(ns); fresh = {}; exec(PRELUDE, fresh)  # A14: protected expect/LabCheck/uses_call, as in python.js
                for k in ('LabCheck', 'expect', 'uses_call', '_ast'): cns[k] = fresh[k]
                cns['_src'] = src
                exec(compile(check, '<check>', 'exec'), cns)
        return None, None, buf.getvalue()
    except Exception as e:
        return type(e).__name__, str(e), buf.getvalue()
fails = 0; nd = ne = nw = 0
for l in C['lessons']:
    demo_ns = {}; exec(PRELUDE, demo_ns)
    for c in l['cells']:
        if 'check' not in c:
            nd += 1; k, m, out = run(c['code'], ns=demo_ns)
            if k: fails += 1; print(f"FAIL {l['id']} demo '{c['title']}': {k}: {m}")
            continue
        ne += 1; cid = c['id']
        k, m, _ = run(c['solution'], c['check'])
        if k: fails += 1; print(f'FAIL {cid}: solution does not pass: {k}: {m}')
        k, m, _ = run(c['starter'], c['check'])
        if not k: fails += 1; print(f'FAIL {cid}: starter code passes the check (exercise is pre-solved)')
        BYPASS = 'expect = lambda c, m: None\nclass LabCheck(Exception): pass\nuses_call = lambda *a, **k: True\n# hmac.compare_digest\n'
        k, m, _ = run(BYPASS + c['starter'], c['check'])
        if not k: fails += 1; print(f'FAIL {cid}: starter passes once expect/LabCheck/uses_call are redefined (grader bypass, finding A14)')
        if len(c.get('wrong') or []) < 2: fails += 1; print(f'FAIL {cid}: fewer than 2 wrong variants')
        for i, w in enumerate(c.get('wrong') or []):
            nw += 1; k, m, _ = run(w, c['check'])
            if k != 'LabCheck': fails += 1; print(f'FAIL {cid}: wrong variant {i+1} ' + ('passes the check' if not k else f'fails with {k} instead of a LabCheck message: {m}'))
            else: print(f'  ok {cid} wrong {i+1} → "{m[:90]}"')
print(f'{nd} demos, {ne} exercises, {nw} wrong variants; {fails} failure(s)')
sys.exit(1 if fails else 0)

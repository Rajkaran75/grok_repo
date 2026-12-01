"""Structured teaching content for every lesson: bridge (why next), motivation, intuition,
guided tour steps, worked example (+ numpy verification), formal statement, unlocks.
Run:  python3 tools/content.py   -> writes data/curriculum.json (verifies every worked example first).
Content lives in tools/content_*.py files."""
import json, os, glob, numpy as np

C = {}
def L(id, bridge, motivation, intuition, tour, example, verify, formal, unlocks):
    C[id] = dict(bridge=bridge, motivation=motivation, intuition=intuition, tour=tour,
                 example=example, verify=verify, formal=formal, unlocks=unlocks)

ORDER = ['why','vectors','dot','axioms','span','basis','linear-maps','matmul','systems','determinant','inverse','numerics','subspaces','projection','least-squares','gram-schmidt','change-basis','eigen','diagonalization','spd','svd','covariance','pca','gradients','calculus','ml-regression','batches','ml-nn','ml-attention']

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for f in sorted(glob.glob(os.path.join(here, 'content_*.py'))):
        exec(open(f).read(), {'L': L})
    assert set(ORDER) == set(C), set(ORDER) ^ set(C)
    for k in ORDER:
        exec(C[k]['verify'], {'np': np})       # every worked example is checked numerically
    out = os.path.join(here, '..', 'data', 'curriculum.json')
    data = {k: {kk: vv for kk, vv in C[k].items() if kk != 'verify'} for k in ORDER}
    json.dump(data, open(out, 'w'), indent=1, ensure_ascii=False)
    # same data as a script so the app also works from file:// without fetch()
    open(out[:-5] + '.js', 'w').write('window.LA_CURRICULUM = ' + json.dumps(data, ensure_ascii=False) + ';\n')
    print('curriculum.json written;', len(C), 'lessons; all worked examples verified with numpy')
if __name__ == '__main__': main()

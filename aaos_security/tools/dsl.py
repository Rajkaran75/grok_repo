"""Small helpers so lesson files stay readable. See tools/build.py for the checks applied to the result."""
import textwrap
def d(s): return textwrap.dedent(s).strip('\n')
def mc(id, kind, stem, correct, wrong):
    """correct = (text, why); wrong = [(text, why, mis, (lesson, section, find)), x3]"""
    return dict(id=id, type='mc', kind=kind, stem=stem, correct=correct, wrong=wrong)
def num(id, kind, stem, answer, tol, why, wrong, otherwise, unit=None, placeholder=None):
    """wrong = [(value, feedback, (lesson, section, find))]; otherwise = (feedback, (lesson, section, find))"""
    return dict(id=id, type='numeric', kind=kind, stem=stem, answer=answer, tol=tol, why=why, wrong=wrong, otherwise=otherwise, unit=unit, placeholder=placeholder)
def demo(title, code, predict=None, prompt=None):
    return dict(title=title, code=d(code), predict=predict, prompt=prompt)
def ex(id, title, prompt, starter, solution, check, hints, review, wrong, success=None):
    """wrong = list of complete wrong programs that must FAIL the check with a LabCheck message"""
    return dict(id=id, title=title, prompt=prompt, starter=d(starter), solution=d(solution), check=d(check), hints=hints, review=review, wrong=[d(w) for w in wrong], success=success)
def lesson(**k): return k

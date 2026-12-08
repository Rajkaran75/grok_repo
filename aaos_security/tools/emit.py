"""Write a generated file, or with AL_CHECK=1 only compare it with the file on disk (used by tests/run_all.sh so a
test run never rewrites the tree). In check mode a stale file is reported and the process exits 1 at the end."""
import atexit, os, sys
CHECK = os.environ.get('AL_CHECK') == '1'
_stale = []
def emit(path, text):
    if CHECK:
        try: cur = open(path, encoding='utf-8').read()
        except FileNotFoundError: cur = None
        if cur != text: _stale.append(os.path.relpath(path))
        return
    with open(path, 'w', encoding='utf-8') as f: f.write(text)
@atexit.register
def _report():
    if CHECK:
        if _stale:
            print('STALE generated file(s): ' + ', '.join(_stale) + '. Run: python3 tools/gen_glossary.py && python3 tools/build.py && python3 tools/gen_research.py')
            os._exit(1)
        print('generated files are up to date')

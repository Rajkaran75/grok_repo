"""Privacy rule: the owner's username, real name and e-mail must not appear anywhere in the project.
Equivalent to a case-insensitive `grep -rE` for the banned strings over the whole tree (excluding .git, node_modules
and research-cache), plus git authors/committers and git config. The banned strings are stored only as SHA-256
hashes, so this test does not itself publish them: every substring of the right length is hashed and compared.
Usage: python3 tests/check_privacy.py [DIR]   (DIR defaults to the project root; git checks run only if DIR is a git checkout)"""
import hashlib, os, subprocess, sys
BANNED = {  # length -> sha256 of the lower-case string
    (8, '2e4d22daf0720bbd19fc14e40d8d6d6e5d3d99cbe5dfabbf139f2af6a4c82c16'),
    (4, '8d6aa946308a9f31cbfbb0c924b5ae347c9298445555bc99a76a3093f408079c'),
    (10, '0f50aa74401a62975a496478f4c9c089a59fbf3ef9a5cdb2141e36dd61c0a83c'),
}
LENS = sorted({n for n, _ in BANNED}); HASHES = {h for _, h in BANNED}
def hit(text):
    t = text.lower()
    for n in LENS:
        for i in range(len(t) - n + 1):
            s = t[i:i + n]
            if s[0].isalnum() and hashlib.sha256(s.encode()).hexdigest() in HASHES: return i
    return None
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))  # optional: scan another tree (e.g. the assembled Pages _site)
SKIP = {'.git', 'node_modules', 'research-cache'}
bad = []; n = 0
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in SKIP]
    for f in files:
        p = os.path.join(d, f); n += 1
        try: data = open(p, 'rb').read()
        except OSError: continue
        if b'\0' in data[:4096]: continue  # binary
        i = hit(data.decode('utf-8', 'ignore'))
        if i is not None: bad.append(os.path.relpath(p, ROOT))
        if hit(os.path.relpath(p, ROOT)) is not None: bad.append('path name: ' + os.path.relpath(p, ROOT))
def git(*a):
    try: return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True).stdout
    except FileNotFoundError: return ''
if len(sys.argv) <= 1 and hit(git('log', '--all', '--format=%an %ae %cn %ce')) is not None: bad.append('git author/committer metadata')
if len(sys.argv) <= 1 and hit(git('config', '--list', '--local')) is not None: bad.append('git config (user or remote URL)')
for b in bad: print('FAIL privacy:', b)
print(f'{"PASS" if not bad else "FAIL"} privacy: scanned {n} files + git metadata; {len(bad)} hit(s)')
sys.exit(1 if bad else 0)

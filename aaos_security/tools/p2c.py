from dsl import *
L = []
L.append(lesson(
id='hardening', part='p2', title='Hardening: memory safety, system-call filters and process splitting',
summary='Make bugs rarer and their consequences smaller: memory-safe languages, seccomp filters, sanitizers and fuzzing, and splitting risky parsers into tightly limited processes.',
prereqs=['selinux'], tara=['TS05', 'TS14'], sources=['aosp-rust', 'android-seccomp', 'aosp-fuzz', 'aosp-selinux', 'nvd-stagefright', 'nvd-blueborne'],
widgets=['seccompSim'],
bridge=d('''<p>Lesson 10 contained a compromised process with a policy. This lesson works on the compromise itself. TS05 (a booby-trapped media file) and TS14 (a bug in the Bluetooth software reached by a nearby attacker) are both memory-safety bugs in code that reads untrusted input.</p>'''),
motivation=d('''
<p>In 2015 a family of bugs in Android's media library, libstagefright, showed how dangerous a media <dfn data-term="parser">parser</dfn> (code that reads a structured file or message) can be. One of them, CVE-2015-1538, is an integer overflow in MP4 parsing that allows remote code execution on Android before 5.1.1 LMY48I. A <dfn data-term="CVE">CVE</dfn> identifier is the public ID given to a known vulnerability. In 2017, CVE-2017-0781, part of the "BlueBorne" set, allowed remote code execution in Android's Bluetooth component from Android 4.4.4 to 8.0, reachable by a nearby attacker.</p>
<p>Both bugs sit in code that a head unit runs all day on input it does not control: songs from USB sticks and phones, Bluetooth packets from anything nearby. You cannot avoid parsing untrusted input on an infotainment system. You can make parsers safer and make each one's failure small.</p>'''),
intuition=d('''
<p><b>1. Memory safety.</b> Most severe bugs in C and C++ parsers are memory-safety bugs: reading or writing outside a buffer, using memory after freeing it. A <dfn data-term="memory-safe language">memory-safe language</dfn> rules these out by construction. Android supports platform components written in <dfn data-term="Rust">Rust</dfn>, which gives memory-safety guarantees with performance similar to C and C++. New parsers are the best place to start.</p>
<p><b>2. Find bugs before attackers do.</b> <dfn data-term="fuzzing">Fuzzing</dfn> feeds a program huge numbers of automatically mutated inputs and watches for crashes. A <dfn data-term="sanitizer">sanitizer</dfn> is a compiler option that adds checks so memory errors crash immediately and visibly during testing instead of silently corrupting memory.</p>
<p><b>3. Privilege separation.</b> Split risky work into small processes that hold only what they need. Android 7.0 split the old all-in-one media server into several processes, so the one that parses files no longer holds camera or audio rights. Each piece gets its own SELinux domain.</p>
<p><b>4. Limit system calls.</b> A <dfn data-term="system call">system call</dfn> is how a process asks the kernel to do something: open a file, start a program, open a network connection. <dfn data-term="seccomp">seccomp</dfn> lets a process install a filter that allows only the system calls it needs; any other call is refused by the kernel. A media decoder needs to read data and allocate memory. It never needs to start a new program or open a network socket, so the injected code cannot either.</p>
<p>Use the filter below: switch off what the decoder never needs and see whether decoding still works.</p>'''),
tour=['With everything allowed, the injected code can call execve, socket and ptrace. What could it do with each?', 'Untick <b>execve</b>, <b>socket</b> and <b>ptrace</b>. Does decoding still work?', 'Now untick <b>mmap</b>. What happens to decoding? What would a driver notice?', 'Which of the four hardening ideas would have stopped the 2015 bug from being reachable at all?'],
selfcheck='Why is the minimal allowlist taken from traces of <i>normal</i> decoding and not from a list of "dangerous" calls?',
examples=[
 ('Routine: building an allowlist from traces', d('''<p>Run the decoder on a large, varied set of real media files and record every system call. The union of those calls is the candidate allowlist: here <code>openat, read, mmap, futex, ioctl, write, close</code>. Then test again with files not used to build the list, and keep the filter in a logging mode long enough to catch rare paths before enforcing it. Calls never seen (<code>execve</code>, <code>socket</code>, <code>ptrace</code>) are refused. An allowlist fails safe for new attacks: a call nobody thought of is still blocked.</p>''')),
 ('Edge case: the filter that breaks a feature', d('''<p>An engineer builds the allowlist from one test MP3. Later, a driver plays a file that uses a different codec path, which needs one more call. The decoder is killed and the song does not play. Nothing was attacked, but a security control just broke a feature. The fix is better traces (many formats, many devices), a logging period, and graceful failure: the media app shows "cannot play this file" instead of crashing the whole audio stack.</p>''')),
],
mistakes=d('''Writing a denylist of "dangerous" calls instead of an allowlist. Building the allowlist from too few inputs. Rewriting everything in Rust at once instead of starting with the parsers that read untrusted input. Fuzzing without sanitizers, so silent memory corruption is missed. Splitting processes but giving the pieces the same broad SELinux domain.'''),
formal=d('''
<p><b>Sources.</b> AOSP: Android supports native platform components in Rust, providing memory-safety guarantees with C and C++-like performance. Android developers blog (20 July 2017): seccomp filters in Android O restrict which system calls apps can make. AOSP also documents fuzzing and sanitizer tooling. AOSP SELinux documentation records the Android 7.0 split of the media server into smaller processes. NVD: CVE-2015-1538 (integer overflow in libstagefright MP4 parsing, remote code execution, Android before 5.1.1 LMY48I); CVE-2017-0781 (remote code execution in the Android Bluetooth component, Android 4.4.4 to 8.0).</p>
<p><b>Allowlist rule.</b> Let N be the set of system calls observed across normal executions. A filter allowing exactly N keeps normal behaviour (if the traces were complete) and blocks every call outside N, including ones an attacker would need. If traces miss a rare call c ∈ true normal behaviour, the filter breaks a feature: this is the cost to manage.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> A seccomp filter costs almost nothing per call, but an incomplete allowlist kills a feature (a song that will not play). Process splitting costs some memory and IPC latency per media session; on modern head units this is small, but measure it against your boot-time and audio-start targets. Rust costs team training and some build complexity, paid back in fewer emergency patches. Fuzzing costs compute time in the build pipeline, not driver time. Design failure to be graceful: a refused file shows an error, the audio service keeps running.</p>'''),
cells=[
 ex('hardening-ex', 'Build a minimal system-call allowlist',
    '<p>Write <code>allowlist(traces)</code> returning the set of all system calls seen in a list of normal traces (each trace is a list of names), and <code>check(allow, trace)</code> returning the list of calls in <code>trace</code> that the filter would block, in order.</p>',
    '''
def allowlist(traces):
    ...
def check(allow, trace):
    ...
''',
    '''
def allowlist(traces):
    s = set()
    for t in traces:
        s |= set(t)
    return s
def check(allow, trace):
    return [c for c in trace if c not in allow]
''',
    '''
normal = [["openat", "read", "mmap", "close"], ["openat", "read", "futex", "write", "close"], ["openat", "ioctl", "read", "close"]]
expect('allowlist' in globals() and 'check' in globals(), "Define allowlist(traces) and check(allow, trace).")
a = allowlist(normal)
expect(isinstance(a, set), "allowlist should return a set.")
expect("execve" not in a and "socket" not in a, "Only calls seen in normal traces belong in the allowlist.")
expect(a == {"openat", "read", "mmap", "close", "futex", "write", "ioctl"}, f"The allowlist must contain every call used in any normal trace (the union); got {sorted(a)}.")
expect(check(a, normal[1]) == [], "A normal trace must not be blocked by its own allowlist; otherwise decoding breaks.")
expect(check(a, ["openat", "read", "execve", "socket"]) == ["execve", "socket"], "check should list the blocked calls in order.")
''',
    ['The allowlist is every call seen in <i>any</i> normal trace: a union.', 'Start with an empty set and add each trace\'s calls with <code>|=</code>.', '<code>check</code> keeps the calls that are not in <code>allow</code>, preserving order.'],
    ('hardening', 'example', 'Routine: building an allowlist from traces'),
    ['''
def allowlist(traces):
    s = set(traces[0])
    for t in traces[1:]:
        s &= set(t)
    return s
def check(allow, trace):
    return [c for c in trace if c not in allow]
''', '''
def allowlist(traces):
    return {c for t in traces for c in t} | {"execve", "socket"}
def check(allow, trace):
    return [c for c in trace if c not in allow]
''', '''
def allowlist(traces):
    return {c for t in traces for c in t}
def check(allow, trace):
    return [c for c in trace if c in allow]
'''], success='Union of normal behaviour: everything else, including what an attacker needs, is refused.'),
],
questions=[
 mc('hardening-q1', 'conceptual', 'Why does a seccomp allowlist built from normal decoder traces block calls an attacker\'s injected code needs?',
    ('Decoding never needs those calls, so the kernel refuses them', 'The filter allows only what normal work uses, so new capabilities are denied.'),
    [('seccomp detects malicious code by watching its behaviour', 'seccomp does not judge intent; it checks names of calls against the list.', 'If true, a seccomp filter would be an intrusion detector.', ('hardening', 'intuition', 'allows only the system calls it needs')),
     ('Injected code runs in a different process that has no filter', 'Injected code runs inside the compromised decoder process, under its filter.', 'If true, filters would never affect attackers.', ('hardening', 'intuition', 'so the injected code cannot either')),
     ('The allowlist names every dangerous call that must be blocked', 'That is a denylist, which misses calls nobody thought of.', 'If true, an unlisted dangerous call would pass.', ('hardening', 'example', 'denylist'))]),
 mc('hardening-q2', 'conceptual', 'What does Rust bring to a new media parser?',
    ('It rules out the buffer and use-after-free bugs', 'This is the AOSP rationale for Rust in platform components.'),
    [('Automatic SELinux policies generated for the parser', 'Language and access policy are independent.', 'If true, Rust code would need no SELinux rules.', ('selinux', 'intuition', 'allow rules')),
     ('Encryption of every file the parser reads from USB', 'Rust is a programming language; it does not encrypt input.', 'If true, safer languages would provide confidentiality.', ('hardening', 'intuition', 'memory-safe language')),
     ('Immunity from all bugs, including logic errors', 'Memory safety does not prevent logic bugs.', 'If true, Rust programs would never need fixing.', ('hardening', 'example', 'Rewriting everything in Rust at once'))]),
 mc('hardening-q3', 'tradeoff', 'A tight seccomp filter occasionally kills the decoder on rare files, and the song does not play. What is the best fix?',
    ('Improve traces, log first, fail gracefully; keep the allowlist', 'This keeps protection and removes the feature breakage.'),
    [('Remove the filter; music playback matters more than the filter', 'That reopens TS05 entirely.', 'If true, any rare breakage would justify dropping a control.', ('hardening', 'example', 'Edge case: the filter that breaks a feature')),
     ('Switch to a denylist of execve, socket and ptrace calls instead', 'A denylist misses calls nobody listed.', 'If true, attackers would only use listed calls.', ('hardening', 'example', 'fails safe for new attacks')),
     ('Allow every system call for files larger than 10 MB', 'An attacker would simply make the file larger.', 'If true, file size would be a security property.', ('hardening', 'formal', 'Allowlist rule'))]),
 mc('hardening-q4', 'applied', 'Which hardening step does the Android 7.0 media-server change illustrate?',
    ('Privilege separation of the parser', 'Splitting means a parser compromise gets only the parser\'s rights.'),
    [('A seccomp filter for apps', 'seccomp filters for apps are a separate change (Android O, 2017).', 'If true, the split and the filter would be the same mechanism.', ('hardening', 'formal', '20 July 2017')),
     ('A memory-safe rewrite in Rust', 'The split was about process boundaries, not language.', 'If true, splitting processes would change the language.', ('hardening', 'intuition', 'Privilege separation')),
     ('Fuzzing the parser before release', 'Fuzzing finds bugs; it does not change process structure.', 'If true, testing would restructure the system.', ('hardening', 'intuition', 'Fuzzing'))]),
 num('hardening-n1', 'computational', 'In the simulator trace, 7 calls are used while decoding and 3 only by injected code. With the minimal allowlist, how many of the injected code\'s calls are blocked?',
     3, 0, 'execve, socket and ptrace are not in the normal traces, so all 3 are blocked.',
     [(0, 'With the minimal allowlist, none of the injected-only calls are allowed.', ('hardening', 'example', 'Calls never seen')),
      (7, 'The 7 normal calls stay allowed; otherwise decoding breaks.', ('hardening', 'example', 'Routine: building an allowlist from traces'))],
     ('Which calls are in the allowlist?', ('hardening', 'example', 'Routine: building an allowlist from traces')), unit='calls'),
 num('hardening-n2', 'recall', 'CVE-2017-0781 affected Android versions from 4.4.4 up to which version? (Give the major version number.)',
     8, 0, 'NVD lists Android 4.4.4 to 8.0.',
     [(7, 'The range extends one major version further.', ('hardening', 'motivation', 'from Android 4.4.4 to 8.0'))],
     ('See the motivation section.', ('hardening', 'motivation', 'from Android 4.4.4 to 8.0')), unit='(Android version)'),
],
unlocksText=d('''<p>Part 2 limited what software can do once running. Part 3 asks whether the software is the genuine software at all: lesson 12 starts from the silicon with the hardware root of trust.</p>'''),
ahead=None,
))

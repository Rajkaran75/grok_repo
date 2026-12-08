from dsl import *
L = []
SECOC_LIB = '''
import hmac
from cryptography.hazmat.primitives.cmac import CMAC
from cryptography.hazmat.primitives.ciphers import algorithms
def cmac(key, data):
    c = CMAC(algorithms.AES(key))
    c.update(data)
    return c.finalize()
'''
# ---------------------------------------------------------------- L19
L.append(lesson(
id='secoc', part='p4', title='Authenticated CAN messages (SecOC): MACs, freshness and truncation',
summary='Add a short MAC and a freshness value to safety-relevant CAN frames so receivers reject forged and replayed messages, and size the tag so it fits an 8-byte frame.',
prereqs=['can-gateway', 'foundations'], tara=['TS02', 'TS09'], sources=['autosar-secoc', 'nist-80038b', 'cia-glossary', 'nhtsa-bp', 'pyodide-pkgs'],
widgets=['secocBuilder'],
bridge=d('''<p>Lesson 18 ended with a limit: the gateway cannot tell a forged frame with an allowed ID from a genuine one. Lesson 2 gave the tools: a MAC proves the sender held the key, and a counter proves the message is new. TS09 (risk 3: a recorded door-unlock command is replayed later) and TS02 (forged messages to engine or brake ECUs) are the threats.</p>'''),
motivation=d('''
<p>Anyone who can attach to a CAN bus, for example behind a bumper or a trim panel, can record the frame that unlocks the doors and play it back next week. Any ECU that has been compromised can send frames with any ID. On a classic CAN bus, receivers have no way to tell. NHTSA's guidance asks for protection of critical safety messages against spoofing and replay. AUTOSAR's answer is Secure Onboard Communication, which adds a cryptographic tag and a freshness value to protected messages. The hard part is not the cryptography; it is fitting it into 8 bytes, keeping keys in sync, and failing safely when something goes wrong.</p>'''),
intuition=d('''
<p><dfn data-term="SecOC">Secure Onboard Communication (SecOC)</dfn> protects a message by computing a MAC over its ID, payload and a <dfn data-term="freshness value">freshness value</dfn>, usually a counter that increases with every message. The receiver keeps its own copy of the counter, recomputes the MAC, and accepts only if the MAC matches <i>and</i> the freshness value is newer than the last one it accepted. A replayed frame has an old freshness value and is rejected, even though its MAC is genuine.</p>
<p>The MAC is typically CMAC, a MAC built from the AES block cipher, which many ECUs accelerate in hardware. A full AES-CMAC is 128 bits, far too long for an 8-byte classic CAN frame, so SecOC sends a <dfn data-term="truncated MAC">truncated MAC</dfn>: only the first bits. It also sends only the low bits of the freshness value; the receiver rebuilds the full counter from its own copy. A common profile sends a 24-bit MAC and 8 freshness bits, 4 bytes in all.</p>
<p>Truncation is a trade. A forger who guesses a 24-bit tag succeeds with probability 2<sup>-24</sup> per attempt, about one in 16.8 million. That is weak against offline guessing, but on a bus each guess is a real frame, attempts are rate-limited by the bus and the gateway, and failures can be counted and reported (lesson 25). Use the builder below to see what fits, what it costs, and how long guessing would take.</p>'''),
tour=['Start with a 24-bit MAC, 8 freshness bits and a 4-byte signal on classic CAN. Does it fit? What share of the frame is security?', 'Raise the MAC to 64 bits. What happens on classic CAN, and what changes with CAN FD?', 'Press <b>Replay yesterday\'s valid frame</b>. Why is it rejected?', 'Press <b>Send the next genuine frame</b>. Why is it accepted, and what does the receiver remember?', 'Set attempts to 2000 per second. How long would guessing a 24-bit tag take on average?'],
selfcheck='Why does a replayed frame fail even though its MAC was computed with the right key?',
examples=[
 ('Routine: building a door-unlock frame', d('''<p>Signal payload: 4 bytes. Freshness counter at sender: 0x0000012A; send its low 8 bits, 0x2A. Compute AES-CMAC over data ID ‖ payload ‖ full freshness value, keep the first 24 bits. Frame: 4 payload bytes + 1 freshness byte + 3 MAC bytes = 8 bytes, exactly a classic CAN frame; half of it is security data. The receiver last accepted 0x00000129, rebuilds 0x0000012A from the low byte, recomputes the MAC, compares in constant time, accepts, and stores 0x12A.</p>''')),
 ('Edge case: the counters drift apart', d('''<p>An ECU is replaced in a workshop, or a receiver misses a burst of frames while asleep, and its stored counter falls behind by more than the 8 transmitted bits can bridge. Every new frame now fails. For a door lock this is an annoyance; for a brake signal it would be a safety problem. Real designs include a resynchronisation mechanism (for example a periodically broadcast full counter), and the receiving function must have a defined, safe fallback when authentication fails repeatedly: not "ignore SecOC", and not "brake fails". Lesson 26 returns to this.</p>''')),
],
mistakes=d('''Protecting the payload but not the freshness value. Comparing tags with <code>==</code>. One key for every message and every ECU in the fleet. No plan for counter resynchronisation after ECU replacement. Choosing MAC length without considering the attempt rate. Treating SecOC as a replacement for the gateway: it proves who sent a frame, while the gateway limits what may be sent at all.'''),
formal=d('''
<p><b>AUTOSAR SecOC (R22-11).</b> SecOC provides authenticity and integrity protection of messages (in AUTOSAR terms, PDUs); freshness values counter replay. The authenticator (for example a MAC) may be truncated when payload space is limited; configuration profiles include "24Bit-CMAC-8Bit-FV" (24-bit truncated CMAC, 8 transmitted freshness bits). We paraphrase; AUTOSAR text is not reproduced. <b>NIST SP 800-38B</b> specifies CMAC. Classic CAN carries at most 8 data bytes; CAN FD up to 64.</p>
<p><b>What SecOC does not give.</b> Confidentiality. SecOC authenticates messages and does not encrypt them, so anyone on the bus can still read the payload. If a signal is secret, the design needs encryption on top, which costs more bytes and more time.</p>
<p><b>Forgery bound.</b> With a t-bit truncated MAC and an attacker allowed q attempts, the success probability is about q × 2<sup>-t</sup>. At q per second, the expected time to the first success is 2<sup>t</sup> ÷ q seconds.</p>
<p><b>Acceptance rule (simplified).</b> accept ⇔ MAC<sub>t</sub>(K, id ‖ payload ‖ FV) matches in constant time ∧ FV &gt; FV<sub>last</sub>; then FV<sub>last</sub> ← FV.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> SecOC consumes bus bandwidth (half of a classic frame in the 24-bit profile), CPU time on small ECUs (hardware AES helps), key provisioning in the factory and workshop, and counter management. Its UX risk is false rejection: a desynchronised counter makes a genuine command fail. Spend it where the TARA says: door locks, safety-relevant commands, gateway-crossing messages. Not on every radio-station name. Where frames are full, CAN FD gives room for longer MACs.</p>'''),
cells=[
 demo('SecOC lab: build, verify, replay', SECOC_LIB + '''
KEY = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")   # demo key: a widely published AES test key, never for a real car
DATA_ID = (0x2F1).to_bytes(2, "big")
def build(payload, fv):
    tag = cmac(KEY, DATA_ID + payload + fv.to_bytes(4, "big"))[:3]   # 24-bit truncated MAC
    return payload + bytes([fv & 0xFF]) + tag
frame = build(b"\\x01\\x00\\x00\\x00", 0x12A)
print("frame:", frame.hex(), "length", len(frame), "bytes")

last = 0x129
def receive(frame):
    global last
    payload, fv_low, tag = frame[:4], frame[4], frame[5:]
    fv = (last & ~0xFF) | fv_low
    if fv <= last:
        fv += 0x100
    expected = cmac(KEY, DATA_ID + payload + fv.to_bytes(4, "big"))[:3]
    if not hmac.compare_digest(expected, tag):
        return "reject: MAC"
    if fv <= last:
        return "reject: replay"
    last = fv
    return f"accept, counter now {fv:#x}"
print(receive(frame))
print("replay:", receive(frame))
forged = frame[:3] + b"\\x02" + frame[4:]
print("changed payload:", receive(forged))
''', predict='The same frame is received twice. What does the receiver answer the second time, and why does the reason say MAC rather than replay?'),
 ex('secoc-ex', 'The receiver: rebuild the counter, check the MAC, reject replays',
    '<p>Frames are 4 payload bytes + 1 low freshness byte + 3 MAC bytes. Write <code>accept(key, data_id, frame, last_fv)</code> returning <code>(ok, new_last_fv)</code>. Rebuild the full counter: take <code>last_fv</code> with its low byte replaced by the received byte; if that is not greater than <code>last_fv</code>, add 256. Recompute the 24-bit CMAC over <code>data_id + payload + fv.to_bytes(4, "big")</code>, compare with <code>hmac.compare_digest</code>, and accept only if it matches. <code>new_last_fv</code> is the rebuilt counter when accepted, otherwise <code>last_fv</code>.</p>',
    SECOC_LIB + '''
def accept(key, data_id, frame, last_fv):
    ...
''',
    SECOC_LIB + '''
def accept(key, data_id, frame, last_fv):
    payload, low, tag = frame[:4], frame[4], frame[5:8]
    fv = (last_fv & ~0xFF) | low
    if fv <= last_fv:
        fv += 0x100
    expected = cmac(key, data_id + payload + fv.to_bytes(4, "big"))[:3]
    if hmac.compare_digest(expected, tag):
        return True, fv
    return False, last_fv
''',
    '''
from cryptography.hazmat.primitives.cmac import CMAC as _C
from cryptography.hazmat.primitives.ciphers import algorithms as _alg
def _cmac(k, d):
    c = _C(_alg.AES(k)); c.update(d); return c.finalize()
K = bytes(range(16))  # demo key
ID = b"\\x02\\xf1"
def mk(payload, fv, key=K):
    return payload + bytes([fv & 0xFF]) + _cmac(key, ID + payload + fv.to_bytes(4, "big"))[:3]
expect('accept' in globals(), "Define accept(key, data_id, frame, last_fv).")
f = mk(b"\\x01\\x00\\x00\\x00", 0x12A)
expect(accept(K, ID, f, 0x129) == (True, 0x12A), f"A genuine next frame must be accepted and the counter moved to 0x12A; got {accept(K, ID, f, 0x129)}.")
expect(accept(K, ID, f, 0x12A) == (False, 0x12A), "Replaying the frame after it was accepted must fail: the rebuilt counter is not the one the MAC was made with.")
g = mk(b"\\x01\\x00\\x00\\x00", 0x200)
expect(accept(K, ID, g, 0x1FF) == (True, 0x200), "When the low byte wraps (0x1FF -> 0x200) you must add 256 to rebuild the counter.")
bad = f[:3] + b"\\x02" + f[4:]
expect(accept(K, ID, bad, 0x129)[0] is False, "A changed payload must fail the MAC check.")
expect(accept(bytes(16), ID, f, 0x129)[0] is False, "A frame made with another key must fail.")
expect(uses_call('compare_digest', _src), "Compare tags with hmac.compare_digest.")
''',
    ['Split the frame: <code>frame[:4]</code>, <code>frame[4]</code>, <code>frame[5:8]</code>.', 'Rebuild: <code>fv = (last_fv &amp; ~0xFF) | low</code>; if <code>fv &lt;= last_fv</code> add 0x100.', 'MAC input is <code>data_id + payload + fv.to_bytes(4, "big")</code>; keep <code>[:3]</code> and compare with <code>hmac.compare_digest</code>.'],
    ('secoc', 'formal', 'Acceptance rule'),
    ['''
import hmac
from cryptography.hazmat.primitives.cmac import CMAC
from cryptography.hazmat.primitives.ciphers import algorithms
def accept(key, data_id, frame, last_fv):
    c = CMAC(algorithms.AES(key)); c.update(data_id + frame[:4]); t = c.finalize()[:3]
    return (True, last_fv + 1) if hmac.compare_digest(t, frame[5:8]) else (False, last_fv)
''', '''
import hmac
from cryptography.hazmat.primitives.cmac import CMAC
from cryptography.hazmat.primitives.ciphers import algorithms
def accept(key, data_id, frame, last_fv):
    fv = (last_fv & ~0xFF) | frame[4]
    c = CMAC(algorithms.AES(key)); c.update(data_id + frame[:4] + fv.to_bytes(4, "big")); t = c.finalize()[:3]
    return (True, fv) if hmac.compare_digest(t, frame[5:8]) else (False, last_fv)
''', '''
import hmac
from cryptography.hazmat.primitives.cmac import CMAC
from cryptography.hazmat.primitives.ciphers import algorithms
def accept(key, data_id, frame, last_fv):
    fv = (last_fv & ~0xFF) | frame[4]
    if fv <= last_fv: fv += 0x100
    c = CMAC(algorithms.AES(key)); c.update(data_id + frame[:4] + fv.to_bytes(4, "big")); t = c.finalize()[:3]
    return (True, fv) if t == frame[5:8] else (False, last_fv)
'''], success='Real AES-CMAC, truncated to 24 bits, with a rebuilt freshness counter: the core of a SecOC receiver.'),
],
questions=[
 mc('secoc-q1', 'conceptual', 'A valid door-unlock frame recorded yesterday is sent again today. Why does a SecOC receiver reject it?',
    ('Its freshness value is not newer than the last accepted one', 'Freshness is part of the MAC input; an old counter cannot pass.'),
    [('Its MAC has expired, since tags are only valid for 24 hours', 'MACs do not expire.', 'If true, freshness values would be unnecessary.', ('foundations', 'formal', 'Freshness always needs an extra input')),
     ('The gateway blocks every frame that it has seen before', 'The gateway filters IDs and rates; it keeps no history of frame contents.', 'If true, the gateway alone would stop replay.', ('can-gateway', 'example', 'Edge case: the allowed ID')),
     ('The frame is encrypted with a key that changes daily', 'SecOC authenticates; it does not have to encrypt.', 'If true, the payload would be unreadable on the bus.', ('secoc', 'intuition', 'computing a MAC over its ID, payload and a'))]),
 mc('secoc-q2', 'conceptual', 'Why does SecOC on classic CAN send a truncated MAC instead of the full 128-bit CMAC?',
    ('A classic CAN frame has only 8 data bytes', 'Truncation trades forgery probability for space.'),
    [('Because truncated MACs are stronger than full-length ones', 'Fewer bits means easier guessing.', 'If true, an 8-bit MAC would be strongest.', ('secoc', 'intuition', 'Truncation is a trade')),
     ('Because CMAC can only output 24 bits per message', 'AES-CMAC outputs 128 bits; SecOC keeps a part.', 'If true, no truncation would happen.', ('secoc', 'intuition', 'A full AES-CMAC is 128 bits')),
     ('Because the receiver cannot compute more than 24 bits in time', 'Receivers compute the full MAC and compare the truncated part.', 'If true, CAN FD would not allow longer MACs.', ('secoc', 'cost', 'CAN FD gives room for longer MACs'))]),
 mc('secoc-q3', 'tradeoff', 'Where should a team spend SecOC first, given limited bus bandwidth and ECU CPU?',
    ('On the messages the TARA rates highest', 'SecOC has real costs; spend them where risk is.'),
    [('On every message on every bus, including radio-station names', 'That consumes bandwidth for no risk reduction.', 'If true, cost would not matter.', ('secoc', 'cost', 'Not on every radio-station name')),
     ('On no message at all', 'The gateway cannot prove origin.', 'If true, allowed IDs could never be forged.', ('can-gateway', 'example', 'Edge case: the allowed ID')),
     ('Only on messages that come from the head unit', 'Compromised ECUs elsewhere and devices on the bus are also threats.', 'If true, other ECUs could never be compromised.', ('secoc', 'motivation', 'Any ECU that has been compromised'))]),
 mc('secoc-q4', 'applied', 'After a workshop replaces an ECU, every SecOC frame to it is rejected. What is the most likely cause, and the design fix?',
    ('Its freshness counter is out of sync; resynchronise safely', 'Counters must be restorable after replacement or missed frames.'),
    [('The MAC length is too short; increase it to 128 bits', 'Length does not cause systematic rejection.', 'If true, short MACs would reject genuine frames.', ('secoc', 'example', 'Edge case: the counters drift apart')),
     ('The gateway is blocking the frames; allow every ID', 'The gateway was not changed.', 'If true, ECU replacement would change gateway rules.', ('secoc', 'example', 'its stored counter falls behind')),
     ('SecOC is broken there; disable it on that ECU permanently', 'That reopens TS09 for good.', 'If true, any glitch would justify removing a control.', ('secoc', 'example', 'not "ignore SecOC"'))]),
 num('secoc-n1', 'computational', 'With a 24-bit truncated MAC, what is the probability that one random forgery attempt is accepted? (You can type 2^-24.)',
     2**-24, 1e-15, '2<sup>-24</sup> ≈ 5.96 × 10<sup>-8</sup>, about one in 16.8 million.',
     [(2**-32, 'That is for 32 bits: 24 MAC bits + 8 freshness bits. The freshness bits are not secret.', ('secoc', 'intuition', 'succeeds with probability 2')),
      (1/24, 'There are 2^24 possible tags, not 24.', ('secoc', 'intuition', 'succeeds with probability 2'))],
     ('One over the number of possible t-bit tags.', ('secoc', 'formal', 'Forgery bound')), placeholder='e.g. 2^-16'),
 num('secoc-n2', 'computational', 'In the 24-bit MAC, 8-bit freshness profile on classic CAN, what percentage of the 8 data bytes is security data?',
     50, 0.01, '3 MAC bytes + 1 freshness byte = 4 of 8 bytes = 50 %.',
     [(37.5, 'You counted only the MAC (3 bytes). The freshness byte is security data too.', ('secoc', 'example', 'half of it is security data')),
      (0.5, 'That is the fraction; the question asks for a percentage.', ('secoc', 'example', 'half of it is security data'))],
     ('(MAC bytes + freshness bytes) ÷ 8 × 100.', ('secoc', 'example', 'Routine: building a door-unlock frame')), unit='%'),
],
unlocksText=d('''<p>Frames on the bus are now authenticated. But in our Aurora design the head unit and the instrument cluster share one chip. Lesson 20 looks at the boundary between them.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L20
L.append(lesson(
id='hypervisor', part='p4', title='The hypervisor boundary: one chip, two worlds',
summary='When the infotainment system and the instrument cluster run as virtual machines on one chip, every shared device and memory region is a door. Keep them few, one-way and strictly validated.',
prereqs=['selinux', 'ee-arch'], tara=['TS16', 'TS02'], sources=['aosp-auto-virt', 'aosp-avf', 'aosp-avf-sec', 'nhtsa-bp'],
widgets=['domainSep'],
bridge=d('''<p>Lesson 4 introduced hypervisors and VMs; lesson 10 showed policy containing a compromised process. Here the container is a whole virtual machine. TS16 (risk 2: code in the Android VM breaks out through a shared device or shared memory into the instrument-cluster VM) is rated Severe in impact because the cluster shows speed, warning lights and the rear-view camera.</p>'''),
motivation=d('''
<p>Putting the head unit and the cluster on one powerful chip saves cost, weight and cabling, and lets them share graphics, so a navigation arrow can appear in the cluster. But a separate chip gave isolation for free; now isolation is a property of software, the hypervisor, and of every channel the design opens between the VMs. Each such channel is code in the cluster VM reading data produced by the most exposed computer in the car. A parser bug there is a path from a booby-trapped song to the speedometer.</p>'''),
intuition=d('''
<p>The hypervisor gives each VM its own memory and devices. VMs talk only through channels the design creates:</p>
<ul><li><dfn data-term="VirtIO">VirtIO</dfn> devices: a standard way for a VM to use virtual hardware (graphics, input, network, block storage) provided by another VM or the hypervisor. AAOS uses VirtIO so the same Android image can run on different hypervisors.</li>
<li><b>Shared memory</b>: a region both VMs can access, for example a ring buffer of media titles to show in the cluster.</li>
<li><dfn data-term="vsock">vsock</dfn>: a socket-like channel between VMs, often used for control messages.</li></ul>
<p>The rules for a channel into a safety VM: have as few as possible; make data flow one way (the cluster reads, it never takes commands from Android); make the receiver validate every message (fixed sizes, bounds checks, no pointers, no variable-length fields it cannot check). This is <dfn data-term="domain separation">domain separation</dfn>. The smaller the hypervisor itself, the less there is to get wrong: Android's own protected hypervisor, <dfn data-term="pKVM">pKVM</dfn>, keeps its most privileged part to roughly ten thousand lines of code, against about twenty million in the Linux kernel.</p>
<p>Configure the channels below. Find a configuration with no risky path that still keeps the map tiles and media titles in the cluster.</p>'''),
tour=['With all channels enabled and nothing validated, how many risky paths are there?', 'Disable the vsock control channel. Which feature, if any, did you lose?', 'Make the map-tile and media channels validated and one-way. Is any risky path left?', 'Why is the virtual CAN device not counted as a path into the cluster VM?'],
selfcheck='Why is "the cluster only reads" an important property, even if every message is validated?',
examples=[
 ('Routine: a validated one-way media channel', d('''<p>The Android VM writes records of exactly 64 bytes into a shared ring buffer: a 1-byte type, a 1-byte length, and up to 62 bytes of UTF-8 title. The cluster VM reads only; it never writes to the buffer except its own read index in a separate page. It checks that the type is known, that the length is at most 62, and that the bytes decode; anything else is dropped and counted. A compromised Android can show a wrong song title in the cluster. It cannot run code there.</p>''')),
 ('Edge case: the trusted length field', d('''<p>A first version of the parser copies <code>length</code> bytes from the record into a 62-byte buffer without checking <code>length</code>. Android normally writes at most 62, so testing never fails. An attacker in the Android VM writes 255. The copy runs past the buffer in the cluster VM: memory corruption on the safety side, which is TS16. One bounds check prevents it, and fuzzing the parser with random records would have found it.</p>''')),
],
mistakes=d('''Opening channels "for flexibility". Bidirectional control channels from Android to the cluster. Parsers in the cluster that trust lengths and offsets from Android. Large shared memory regions mapped writable on both sides. Treating the hypervisor as a substitute for gateway rules on vehicle traffic.'''),
formal=d('''
<p><b>AOSP.</b> AAOS uses VirtIO to run on hypervisors, so the Android guest VM is portable across hypervisors and hardware platforms. The Android Virtualization Framework uses pKVM; AOSP notes that pKVM's EL2 (most privileged) portion has roughly 10 thousand lines of code versus about 20 million for the Linux kernel, three orders of magnitude less attack surface. (Automotive hypervisors vary by vendor; the principle of a small trusted core is general.)</p>
<p><b>Channel rule.</b> For each channel c into a safety-relevant VM: risky(c) ⇔ enabled(c) ∧ ¬(oneWay(c) ∧ validated(c)). Goal: no risky channel, with the features that need channels still working.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> One-way, validated channels limit what product teams can build quickly: an "interactive cluster" controlled from Android apps is exactly what this lesson forbids. Fixed-size records cost a little flexibility (long song titles are cut). Validation costs microseconds. A separate hardware chip for the cluster removes the shared-chip risk but costs money and wiring. Most designs keep one chip and accept these limits.</p>'''),
cells=[
 ex('hyp-ex', 'Parse a media record defensively',
    '<p>Records are exactly 64 bytes: byte 0 is the type (only <code>1</code> = title is known), byte 1 is the length, then up to 62 bytes of UTF-8. Write <code>parse(rec)</code> returning the title as a string, or <code>None</code> if anything is wrong: wrong record size, unknown type, length above 62, or bytes that are not valid UTF-8. Never trust the length without checking it.</p>',
    '''
MAX = 62
def parse(rec):
    ...
''',
    '''
MAX = 62
def parse(rec):
    if not isinstance(rec, (bytes, bytearray)) or len(rec) != 64:
        return None
    typ, n = rec[0], rec[1]
    if typ != 1 or n > MAX:
        return None
    try:
        return bytes(rec[2:2 + n]).decode("utf-8")
    except UnicodeDecodeError:
        return None
''',
    '''
def R(typ, n, body):
    b = bytes([typ, n]) + body
    return b + bytes(64 - len(b))
expect('parse' in globals(), "Define parse(rec).")
expect(parse(R(1, 5, b"Hello")) == "Hello", "A valid title record must parse to its text.")
expect(parse(R(1, 255, b"A" * 62)) is None, "Length 255 is larger than 62: reject; trusting it is the edge-case bug in this lesson.")
expect(parse(R(1, 63, b"A" * 62)) is None, "Length 63 is one past the maximum of 62: reject.")
expect(parse(R(9, 3, b"abc")) is None, "Unknown types must be dropped.")
expect(parse(R(1, 2, b"\\xff\\xfe")) is None, "Invalid UTF-8 must be rejected, not crash the reader.")
expect(parse(b"\\x01\\x03abc") is None, "Records that are not exactly 64 bytes must be rejected.")
expect(parse(R(1, 62, b"B" * 62)) == "B" * 62, "Length exactly 62 is allowed.")
''',
    ['Check the record size first: exactly 64 bytes.', 'Then the type must be 1 and the length at most 62.', 'Decode <code>rec[2:2+n]</code> inside <code>try/except UnicodeDecodeError</code>.'],
    ('hypervisor', 'example', 'Edge case: the trusted length field'),
    ['''
MAX = 62
def parse(rec):
    n = rec[1]
    try:
        return bytes(rec[2:2 + n]).decode("utf-8")
    except UnicodeDecodeError:
        return None
''', '''
MAX = 62
def parse(rec):
    if len(rec) != 64 or rec[0] != 1:
        return None
    return bytes(rec[2:2 + rec[1]]).decode("utf-8", "replace")
'''], success='Fixed size, known type, bounded length, validated encoding: nothing from Android is trusted.'),
],
questions=[
 mc('hyp-q1', 'conceptual', 'Why is a shared-memory channel from the Android VM to the cluster VM a security concern?',
    ('The cluster reads data written by the most exposed system', 'The channel is attack surface of the cluster VM.'),
    [('Because shared memory is slower than the CAN bus', 'Speed is not the concern.', 'If true, faster memory would be safer.', ('hypervisor', 'motivation', 'A parser bug there')),
     ('Because VirtIO always encrypts the shared memory', 'VirtIO is an interface for virtual devices; it says nothing about encryption.', 'If true, encryption would be the issue.', ('hypervisor', 'intuition', 'VirtIO')),
     ('It is not a concern; the hypervisor checks all shared data', 'The hypervisor maps memory; it does not understand the records.', 'If true, cluster parsers would need no validation.', ('hypervisor', 'intuition', 'make the receiver validate every message'))]),
 mc('hyp-q2', 'conceptual', 'What makes a channel into the cluster VM acceptable in the simulator?',
    ('It is one-way, and every message is validated', 'Both properties are needed; either alone leaves a path.'),
    [('It is enabled in the hypervisor configuration', 'Enabling is what creates the path.', 'If true, more channels would be safer.', ('hypervisor', 'formal', 'Channel rule')),
     ('It carries only graphics, never any commands', 'Graphics data is parsed too.', 'If true, image parsers would never have bugs.', ('hypervisor', 'formal', 'Channel rule')),
     ('It is validated, even if it also accepts commands back', 'Commands back from Android give it control over the cluster.', 'If true, a validated command channel would be one-way.', ('hypervisor', 'intuition', 'make data flow one way'))]),
 mc('hyp-q3', 'tradeoff', 'Product wants Android apps to control which gauges the cluster shows. What is the best answer?',
    ('A few fixed layouts, sent as validated one-way records', 'Keeps a useful feature and keeps the cluster in charge.'),
    [('Open a vsock command channel so apps can control the cluster', 'That is exactly the risky bidirectional control this lesson rules out.', 'If true, the cluster could safely obey a compromised Android.', ('hypervisor', 'cost', 'an "interactive cluster"')),
     ('Refuse any customisation of the cluster, whatever the demand', 'A fixed, validated choice is safe; refusing costs a feature needlessly.', 'If true, every feature crossing the boundary would be unsafe.', ('hypervisor', 'example', 'It cannot run code there')),
     ('Move the cluster into the Android VM to simplify the design', 'That removes the boundary entirely.', 'If true, sharing one VM would isolate them.', ('hypervisor', 'bridge', 'Severe in impact'))]),
 mc('hyp-q4', 'applied', 'Why does AOSP stress that pKVM\'s most privileged part is about 10 thousand lines of code?',
    ('Less privileged code is less attack surface, and reviewable', 'Three orders of magnitude less than the kernel.'),
    [('Because it runs faster than Linux for every workload', 'The point is assurance, not speed.', 'If true, line count would be a performance metric.', ('hypervisor', 'formal', 'three orders of magnitude less attack surface')),
     ('Because it replaces SELinux inside the Android VM', 'pKVM and SELinux address different boundaries.', 'If true, VMs would not need policies.', ('hypervisor', 'formal', 'Android Virtualization Framework')),
     ('Because AAOS requires pKVM for the instrument cluster', 'Automotive hypervisors vary by vendor.', 'If true, all cars would run pKVM.', ('hypervisor', 'formal', 'Automotive hypervisors vary by vendor'))]),
 num('hyp-n1', 'computational', 'Roughly how many times smaller is pKVM\'s EL2 portion than the Linux kernel, using AOSP\'s figures (10 thousand vs 20 million lines)?',
     2000, 0.01, '20,000,000 ÷ 10,000 = 2,000, which AOSP describes as three orders of magnitude.',
     [(1000, 'Three orders of magnitude is the rounded description; compute the ratio.', ('hypervisor', 'formal', 'roughly 10 thousand lines')),
      (200, 'Check the zeros: 20 million ÷ 10 thousand.', ('hypervisor', 'intuition', 'roughly ten thousand lines'))],
     ('Divide the two line counts.', ('hypervisor', 'intuition', 'roughly ten thousand lines')), unit='times'),
 num('hyp-n2', 'computational', 'The simulator has 4 channels; 3 lead into the cluster VM. If all are enabled and none is validated or one-way, how many risky paths are there?',
     3, 0, 'The three channels into the cluster are risky; the virtual CAN device goes to the gateway, not into the cluster VM.',
     [(4, 'The virtual CAN device does not lead into the cluster VM.', ('hypervisor', 'formal', 'Channel rule'))],
     ('Count enabled channels into the cluster that are not both one-way and validated.', ('hypervisor', 'formal', 'Channel rule')), unit='paths'),
],
unlocksText=d('''<p>Every control so far must be kept up to date in cars on the road for years. Lesson 21 secures the update path itself, against stolen keys, stale servers and old versions.</p>'''),
ahead=None,
))

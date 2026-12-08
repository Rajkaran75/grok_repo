from dsl import *
L = []
L.append(lesson(
id='physical-diag', part='p3', title='Physical, debug and diagnostic access',
summary='Debug connectors on the board, the storage chip, and the diagnostic services every ECU offers to workshop tools: how to keep them for the people who need them and away from everyone else.',
prereqs=['ee-arch', 'hw-rot', 'tara'], tara=['TS10', 'TS11'], sources=['nhtsa-bp', 'autosar-dcm', 'iso14229', 'iso13400', 'keen-bmw', 'checkoway2011'],
widgets=['diagGate'],
bridge=d('''<p>Lessons 12 to 15 protected boot, keys and data with hardware. Physical access tests those protections directly. TS10 (risk 4: a test or debug connector left active on production units gives full control) is one of the three highest risks in the TARA, and TS11 (risk 3: an unauthorised diagnostic session is routed through the head unit to reprogram another ECU) uses the head unit as a stepping stone.</p>'''),
motivation=d('''
<p>Engineers need deep access during development: a console to see boot logs, a hardware debugger to step through code, a way to install test builds. Workshops need diagnostic access for the car's whole life: read fault codes, update software, calibrate sensors. Every one of those doors is also an attacker's door. Researchers have repeatedly found production units with debug consoles still active, and in 2018 Keen Security Lab showed diagnostic requests sent remotely through a BMW's connected systems reaching the CAN bus. Mechanics' tools were already a remote-entry path in the 2011 study. A single unit opened on a bench is not just one car: keys and firmware extracted from it may unlock attacks on the whole fleet.</p>'''),
intuition=d('''
<p><b>Debug and physical interfaces.</b> <dfn data-term="UART">UART</dfn> is a simple serial connection; on many boards it carries a text console. <dfn data-term="JTAG">JTAG</dfn> is a hardware debug port that can halt the processor and read or write its memory. ADB (lesson 7) is Android's debug bridge over USB or network. The <dfn data-term="eMMC">eMMC</dfn> (or UFS) chip is the main storage, which can be desoldered and read in a reader. Controls: disable or lock JTAG with fuses in production, turn off the UART console or require authentication, ship with ADB disabled and impossible to enable without an authorised unlock, and rely on lessons 12 to 15 so that reading the storage chip yields only signed, encrypted data. Hiding a connector under a sticker is not a control.</p>
<p><b>Diagnostics.</b> <dfn data-term="UDS">Unified Diagnostic Services (UDS)</dfn> is the standard request/response protocol between a tester (the client) and an ECU (the server). Powerful services are locked until the tester proves its right. Two ways:</p>
<ul><li><dfn data-term="SecurityAccess">SecurityAccess (service 0x27)</dfn>: the ECU sends a random seed, the tester returns a key computed from it. If the computation is a secret algorithm or key shared across a fleet, one leak breaks every car. The ECU counts failed attempts and enforces a delay.</li>
<li><dfn data-term="UDS Authentication">Authentication (service 0x29)</dfn>: the tester proves its identity with a certificate (lesson 3) and a private key, and the ECU checks the chain to a trust anchor. One leaked tool key can be revoked without changing every car.</li></ul>
<p><dfn data-term="DoIP">DoIP</dfn> (diagnostics over IP) carries UDS over Ethernet, through the vehicle's gateway. The head unit has a network connection and, often, a path to the gateway: it must never become a <dfn data-term="diagnostic bridge">diagnostic bridge</dfn> that forwards requests from apps or the internet into the vehicle. Explore how long guessing a SecurityAccess key takes below.</p>'''),
tour=['With a 16-bit key, 3 attempts before a 10-second delay: how long does guessing take?', 'Set the delay to 0. What changes, and which part of the protection was doing the work?', 'Raise the key to 32 bits. Why does the widget still warn about a shared algorithm?', 'Read the note about service 0x29. What does a certificate give that a longer key does not?'],
selfcheck='A supplier says "our seed-key algorithm is secret, so 0x27 is secure". What two questions do you ask?',
examples=[
 ('Routine: the attempt counter and delay', d('''<p>The tester requests a seed, sends a wrong key: the ECU answers with negative response code (NRC) 0x35, invalidKey. After the configured number of failures it answers 0x36, exceededNumberOfAttempts, and starts a delay; any attempt during the delay gets 0x37, requiredTimeDelayNotExpired. With a 16-bit key (expected 2<sup>15</sup> = 32,768 guesses), 3 attempts per 10-second delay means about 32,768 ÷ 3 × 10 s ≈ 109,000 s, roughly 30 hours, for one ECU. Without the delay and at 20 ms per try: under 11 minutes.</p>''')),
 ('Edge case: the head unit as diagnostic bridge', d('''<p>A diagnostics app on the head unit lets the dealer run tests over Wi-Fi. It forwards UDS requests from the app's network service to the gateway. The service checks a password that is the same on every car. Anyone on the car's hotspot who learns that password can now send reprogramming requests to the brake ECU: TS11. The fix is layered: the head unit forwards no diagnostic traffic in normal operation; the gateway accepts diagnostic sessions only from the diagnostic port or an authenticated tester; and safety ECUs require 0x29 certificate authentication for reprogramming.</p>''')),
],
mistakes=d('''Leaving UART consoles and JTAG active in production. Relying on hidden connectors. Using one seed-key secret across the fleet. Allowing unlimited SecurityAccess attempts or no delay. Letting the head unit forward diagnostic requests. Forgetting that diagnostics must still work in the workshop for the car's whole life.'''),
formal=d('''
<p><b>NHTSA 2022 best practices</b> (guidance): limit developer and debugging access in production devices ([T.1]); protect it if it must remain ([T.2]); obscuring connectors is not adequate protection.</p>
<p><b>Standards.</b> UDS is specified in ISO 14229-1 (the 2020 edition was withdrawn on 5 June 2026 and revised by ISO 14229-1:2026; check which edition your projects cite). DoIP is specified in ISO 13400; the 2025 edition of part 2 describes TLS and a DoIP firewall as optional features. AUTOSAR's diagnostic communication manager (R22-11) describes 0x27 with requestSeed/sendKey, an attempt counter and delay timer, negative responses 0x35 (invalidKey), 0x36 (exceededNumberOfAttempts) and 0x37 (requiredTimeDelayNotExpired), and 0x29 Authentication based on certificates.</p>
<p><b>Guessing cost.</b> For a b-bit key with no shortcut, expected guesses are 2<sup>b-1</sup>. With n free attempts per delay d, time ≈ (2<sup>b-1</sup> ÷ n) × d plus the attempt time. Length alone does not help if the algorithm leaks.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Locking debug access costs development convenience: engineers need an authorised unlock procedure for field returns, ideally per unit and logged. Certificate-based 0x29 needs a tester PKI and online or periodic certificate issuance for workshops, including independent ones, which right-to-repair rules in some markets protect; design for them from the start. Delays after failed attempts must not lock out a legitimate technician for an hour after a typo: keep them proportionate. In return, a single unit on a bench no longer opens the fleet.</p>'''),
cells=[
 ex('diag-ex', 'A SecurityAccess attempt counter with delay',
    '<p>Write <code>respond(state, key_ok, now)</code>. <code>state</code> is a dict with <code>fails</code> and <code>locked_until</code>. Rules: if <code>now &lt; locked_until</code>, answer <code>"NRC 0x37"</code> without checking the key. A correct key answers <code>"positive"</code> and resets <code>fails</code> to 0. A wrong key increases <code>fails</code>; when it reaches <code>MAX_FAILS</code>, set <code>locked_until = now + DELAY</code>, reset <code>fails</code> to 0 and answer <code>"NRC 0x36"</code>; otherwise answer <code>"NRC 0x35"</code>. Update <code>state</code> in place and return the answer.</p>',
    '''
MAX_FAILS = 3
DELAY = 10
def respond(state, key_ok, now):
    ...
''',
    '''
MAX_FAILS = 3
DELAY = 10
def respond(state, key_ok, now):
    if now < state["locked_until"]:
        return "NRC 0x37"
    if key_ok:
        state["fails"] = 0
        return "positive"
    state["fails"] += 1
    if state["fails"] >= MAX_FAILS:
        state["locked_until"] = now + DELAY
        state["fails"] = 0
        return "NRC 0x36"
    return "NRC 0x35"
''',
    '''
expect('respond' in globals(), "Define respond(state, key_ok, now).")
s = {"fails": 0, "locked_until": 0}
expect(respond(s, False, 0) == "NRC 0x35", "First wrong key: invalidKey (NRC 0x35).")
expect(respond(s, False, 1) == "NRC 0x35", "Second wrong key: still 0x35.")
expect(respond(s, False, 2) == "NRC 0x36", "Third wrong key reaches MAX_FAILS: exceededNumberOfAttempts (NRC 0x36) and the delay starts.")
expect(s["locked_until"] == 12, f"The delay should end at now + DELAY = 12; locked_until is {s['locked_until']}.")
expect(respond(s, True, 5) == "NRC 0x37", "During the delay even a correct key is refused with 0x37; otherwise guessing continues at full speed.")
expect(respond(s, True, 12) == "positive", "After the delay a correct key is accepted.")
expect(s["fails"] == 0, "A correct key resets the failure count.")
s2 = {"fails": 2, "locked_until": 0}
expect(respond(s2, True, 0) == "positive" and s2["fails"] == 0, "A correct key resets the counter, so a technician's typo does not accumulate.")
''',
    ['Check the delay first: <code>if now &lt; state["locked_until"]: return "NRC 0x37"</code>.', 'Correct key: reset the counter and answer positive.', 'Wrong key: increment; at <code>MAX_FAILS</code> start the delay and reset the counter; else 0x35.'],
    ('physical-diag', 'example', 'Routine: the attempt counter and delay'),
    ['''
MAX_FAILS = 3
DELAY = 10
def respond(state, key_ok, now):
    if key_ok:
        state["fails"] = 0
        return "positive"
    state["fails"] += 1
    return "NRC 0x35"
''', '''
MAX_FAILS = 3
DELAY = 10
def respond(state, key_ok, now):
    if key_ok:
        state["fails"] = 0
        return "positive"
    if now < state["locked_until"]:
        return "NRC 0x37"
    state["fails"] += 1
    if state["fails"] >= MAX_FAILS:
        state["locked_until"] = now + DELAY
        state["fails"] = 0
        return "NRC 0x36"
    return "NRC 0x35"
'''], success='Counter, delay, and no key check during the delay.'),
],
questions=[
 mc('diag-q1', 'conceptual', 'What is the main weakness of SecurityAccess (0x27) with a fleet-wide secret seed-to-key algorithm?',
    ('If the algorithm leaks once, every vehicle using it is open', 'A shared secret has a fleet-wide blast radius; certificates can be revoked per tool.'),
    [('The seed is too short to be random, whatever the ECU does', 'Seed length is not the main issue.', 'If true, a longer seed would fix a leaked algorithm.', ('physical-diag', 'intuition', 'one leak breaks every car')),
     ('UDS cannot carry service 0x27 over DoIP connections', 'UDS services can be carried over DoIP.', 'If true, 0x27 would only work on CAN.', ('physical-diag', 'intuition', 'carries UDS over Ethernet')),
     ('It always allows unlimited attempts at guessing the key', 'Attempt counters and delays are part of the service.', 'If true, NRC 0x36 would not exist.', ('physical-diag', 'example', 'exceededNumberOfAttempts'))]),
 mc('diag-q2', 'conceptual', 'An ECU answers NRC 0x37. What does that mean?',
    ('The required delay after too many failures had not expired', 'requiredTimeDelayNotExpired.'),
    [('The key was wrong, and the ECU is counting the attempt', 'That is 0x35, invalidKey.', 'If true, 0x35 and 0x37 would be the same.', ('physical-diag', 'example', 'NRC) 0x35, invalidKey')),
     ('The maximum number of attempts was just exceeded on this try', 'That is 0x36.', 'If true, there would be no separate 0x36.', ('physical-diag', 'example', '0x36, exceededNumberOfAttempts')),
     ('Access was granted, and the ECU is confirming the new session', 'Granted access is a positive response, not an NRC.', 'If true, negative responses would grant access.', ('physical-diag', 'example', 'Routine: the attempt counter and delay'))]),
 mc('diag-q3', 'tradeoff', 'Independent workshops must keep diagnosing cars for years. Which design keeps both security and repairability?',
    ('Certificate-based 0x29 with a PKI that includes independent workshops', 'Workshops get access through credentials that can be issued and revoked individually.'),
    [('Keep a secret seed-key algorithm and share it only with the main dealers', 'Independent workshops lose access and the shared secret still has a fleet-wide blast radius.', 'If true, a secret known to thousands of dealers would stay secret.', ('physical-diag', 'cost', 'right-to-repair rules')),
     ('Remove authentication from diagnostics so that anyone can repair cars', 'That opens reprogramming to anyone with a cable, or through a bridge.', 'If true, TS11 would vanish without controls.', ('physical-diag', 'example', 'Edge case: the head unit as diagnostic bridge')),
     ('Enforce a one-hour delay after every failed attempt, on every ECU', 'Typos would cost technicians an hour; proportionate delays are enough.', 'If true, longer delays would always be better.', ('physical-diag', 'cost', 'keep them proportionate'))]),
 mc('diag-q4', 'applied', 'What should a production head unit do with diagnostic requests arriving from an app or from the hotspot?',
    ('Not forward them: the head unit is not a diagnostic bridge', 'Diagnostic sessions belong to the diagnostic port or authenticated testers through the gateway.'),
    [('Forward them if they include the dealer password in the request', 'A shared password is a fleet-wide secret on the hotspot.', 'If true, the edge case in this lesson would be safe.', ('physical-diag', 'example', 'password that is the same on every car')),
     ('Forward them only while the car is parked with the ignition on', 'Reprogramming a brake ECU while parked is still TS11.', 'If true, parking would authenticate the sender.', ('physical-diag', 'intuition', 'diagnostic bridge')),
     ('Encrypt and forward them, so nobody on the bus can read them', 'Encryption does not decide whether the sender is authorised.', 'If true, any encrypted request would be legitimate.', ('foundations', 'intuition', 'Encryption gives confidentiality'))]),
 num('diag-n1', 'computational', 'How many guesses are expected, on average, to find a 16-bit SecurityAccess key by trial?',
     32768, 0, 'Expected guesses for a b-bit key are 2<sup>b-1</sup> = 2<sup>15</sup> = 32,768.',
     [(65536, 'That is the worst case (all 2^16 keys). On average you find it halfway.', ('physical-diag', 'formal', 'expected guesses are 2')),
      (16, 'That is the number of bits, not of possible keys.', ('physical-diag', 'formal', 'expected guesses are 2'))],
     ('Half of all possible keys.', ('physical-diag', 'formal', 'expected guesses are 2')), unit='guesses'),
 num('diag-n2', 'computational', 'Ignore the time per attempt. After every 3 failed attempts the ECU enforces a 10-second delay. About how many hours do 32,768 guesses take?',
     30.34, 0.05, '32,768 ÷ 3 ≈ 10,923 delay periods × 10 s ≈ 109,000 s ≈ 30.3 hours.',
     [(109227, 'That is the answer in seconds. Divide by 3600.', ('physical-diag', 'example', 'roughly 30 hours')),
      (273, 'You multiplied by 3 instead of dividing: 3 attempts share each delay.', ('physical-diag', 'formal', 'Guessing cost'))],
     ('Number of delay periods × delay, then convert to hours.', ('physical-diag', 'formal', 'Guessing cost')), unit='hours', placeholder='e.g. 12.5'),
],
unlocksText=d('''<p>Part 3 is complete: the unit boots genuine software, holds its keys in hardware, separates users and resists physical access. Part 4 turns to the radios and buses: lesson 17 maps every wireless entry point and asks which ones the features really need.</p>'''),
ahead=None,
))

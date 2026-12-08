from dsl import *
L = []
# ---------------------------------------------------------------- L17
L.append(lesson(
id='connectivity', part='p4', title='Wireless attack surface: Bluetooth, Wi-Fi, USB, projection and apps',
summary='List every way data reaches the head unit, keep each feature, and shrink what each one exposes: no unauthenticated listeners, short discoverability, isolated parsers.',
prereqs=['hardening', 'tara'], tara=['TS01', 'TS14'], sources=['checkoway2011', 'miller-valasek', 'nvd-blueborne', 'nhtsa-bp', 'aosp-what', 'enisa-cars'],
widgets=['surfaceMap'],
bridge=d('''<p>Lesson 11 made parsers safer and smaller. This lesson applies that to every interface on the head unit. TS01 (risk 3: an attacker on the internet runs their own code on the head unit through a service reachable over cellular, the Jeep pattern) and TS14 (risk 3: a nearby attacker uses a bug in the Bluetooth software) are the two remote-entry threats in our TARA.</p>'''),
motivation=d('''
<p>The 2011 study found remote entry through Bluetooth and cellular radios, CD players and mechanics' tools; the 2015 Jeep work went in over cellular through a service that answered anyone; CVE-2017-0781 ("BlueBorne") allowed code execution in Android's Bluetooth software from nearby. None of these needed the driver to do anything wrong. Customers, meanwhile, expect hands-free calls, music from their phone, a passenger hotspot, phone projection and an app store. Switching features off is not an option. The job is to keep every feature while removing everything an attacker can reach that the feature does not need.</p>'''),
intuition=d('''
<p>For each interface ask three questions:</p>
<ol><li><b>Is it on only when a feature needs it?</b> A Bluetooth radio that is discoverable only during pairing exposes far less than one discoverable all the time.</li>
<li><b>Does anything listen without authentication?</b> The Jeep's open service is the classic case. Every listening service should require authentication, and the TCU and cellular network should not route unsolicited inbound connections to the head unit at all. Treat every outside network as untrusted.</li>
<li><b>Is the code that reads its data isolated?</b> Media from USB and phones, Bluetooth packets, projection streams: each should be read in a small, separate, low-privilege process with a strict SELinux domain and system-call filter (lessons 10 and 11), and, for new code, a memory-safe language.</li></ol>
<p>These steps are <dfn data-term="attack-surface reduction">attack-surface reduction</dfn>. They rarely cost the customer anything they would notice. The Wi-Fi hotspot is a special case: devices on it are strangers' phones, so the hotspot network must be isolated from the head unit's own services and from the vehicle. Bluetooth <dfn data-term="pairing">pairing</dfn> (the step where a phone and the car establish a shared key, with the user confirming a code) should use modern secure pairing modes and should be possible only from the car's screen.</p>
<p>The map below scores exposure with illustrative weights: more reach, an unauthenticated or always-discoverable listener, and non-isolated parsing all raise it. Lower the score without turning features off.</p>'''),
tour=['Note the starting score with all features on. Which two interfaces are marked as always listening?', 'Untick "always discoverable / listening" for Bluetooth and Wi-Fi. How far does the score fall, and did you lose a feature?', 'Tick "parsing isolated" for every interface. What is the lowest score with all six features still on?', 'Now switch off the app store. Compare that saving with what isolation gave you.'],
selfcheck='Which interface in our Aurora unit can be reached from anywhere in the world, and what must stand between it and the head unit\'s services?',
examples=[
 ('Routine: the Bluetooth review', d('''<p>Feature list: hands-free calls, audio streaming, contact sync. Review: the radio is connectable to paired phones but discoverable only while the pairing screen is open; pairing requires confirming a code on the screen; profiles not used by any feature are disabled; the Bluetooth software is patched monthly (lesson 24) and runs in its own process with a strict SELinux domain. Score contribution drops from 12 to 2 in the map, with no feature lost.</p>''')),
 ('Edge case: the convenient debug service', d('''<p>A supplier leaves a small web service listening on the head unit's Wi-Fi interface "for field diagnostics". It needs no password, because only engineers know the port. Every passenger who joins the hotspot is now on the same network as that service. This is the Jeep pattern again, at shorter range. Remove it in production builds; if field diagnostics are needed, use the authenticated paths from lesson 16.</p>''')),
],
mistakes=d('''Leaving Bluetooth discoverable permanently. Placing hotspot clients on the same network as head-unit services. Leaving development services listening in production. Parsing media in a process with broad rights. Assuming the cellular network will filter inbound traffic for you without checking the contract and the TCU configuration.'''),
formal=d('''
<p><b>Sources.</b> Checkoway et al. (2011): remote exploitation through mechanics' tools, CD players, Bluetooth and cellular radio. Miller and Valasek (2015): exposed D-Bus service on port 6667 reachable over cellular. NVD CVE-2017-0781: remote code execution in the Android Bluetooth component (Android 4.4.4 to 8.0). NHTSA (2022) [T.14]: treat external networks as untrusted. ENISA (2019) publishes good practices for connected cars.</p>
<p><b>Rule.</b> For each interface i with features F(i): expose(i) should be the minimum that F(i) requires. Every listener authenticates; every parser of external data runs isolated; nothing is reachable from outside that no feature needs.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Done well, this lesson's controls cost the driver almost nothing: discoverability only during pairing adds no steps (the user already opens the pairing screen), isolated parsers add a little memory, and blocking unsolicited inbound connections removes nothing a customer uses. The costs are engineering ones: process splitting, policy and testing across many phones. Do not "solve" exposure by removing features; customers then plug in aftermarket boxes with no security at all.</p>'''),
cells=[
 ex('conn-ex', 'Score the surface and find the best change',
    '<p>The dict <code>IFACES</code> gives each interface\'s reach weight. A state maps interface ids to dicts with <code>on</code>, <code>exposed</code> and <code>isolated</code>. Score = sum over interfaces that are on of <code>reach × (3 if exposed else 1) × (1 if isolated else 2)</code>. Write <code>score(state)</code> and <code>best_single_fix(state)</code>, which returns the <code>(interface, change)</code> pair, where change is <code>"unexpose"</code> or <code>"isolate"</code>, that lowers the score most without switching anything off.</p>',
    '''
IFACES = {"cell": 3, "wifi": 2, "bt": 2, "usb": 1, "proj": 1, "apps": 2}
def score(state):
    ...
def best_single_fix(state):
    ...
''',
    '''
IFACES = {"cell": 3, "wifi": 2, "bt": 2, "usb": 1, "proj": 1, "apps": 2}
def score(state):
    total = 0
    for k, reach in IFACES.items():
        s = state[k]
        if s["on"]:
            total += reach * (3 if s["exposed"] else 1) * (1 if s["isolated"] else 2)
    return total
def best_single_fix(state):
    best, best_score = None, score(state)
    for k in IFACES:
        for change, field, value in (("unexpose", "exposed", False), ("isolate", "isolated", True)):
            if state[k][field] == value:
                continue
            trial = {x: dict(v) for x, v in state.items()}
            trial[k][field] = value
            sc = score(trial)
            if sc < best_score:
                best, best_score = (k, change), sc
    return best
''',
    '''
S = {k: {"on": True, "exposed": k in ("bt", "wifi"), "isolated": False} for k in ["cell", "wifi", "bt", "usb", "proj", "apps"]}
expect('score' in globals() and 'best_single_fix' in globals(), "Define score(state) and best_single_fix(state).")
expect(score(S) == 38, f"Starting state should score 38 (cell 6 + wifi 12 + bt 12 + usb 2 + proj 2 + apps 4); got {score(S)}.")
off = {k: dict(v) for k, v in S.items()}; off["apps"]["on"] = False
expect(score(off) == 34, "Interfaces that are off contribute nothing.")
f = best_single_fix(S)
expect(f in (("wifi", "unexpose"), ("bt", "unexpose")), f"The largest single saving is to stop Wi-Fi or Bluetooth listening/discoverable (12 -> 4); got {f}.")
done = {k: {"on": True, "exposed": False, "isolated": True} for k in S}
expect(score(done) == 11, "All features on, nothing exposed, everything isolated: 11.")
expect(best_single_fix(done) is None, "When nothing can improve, return None.")
before = {k: dict(v) for k, v in S.items()}; best_single_fix(S)
expect(S == before, "Do not modify the caller's state while trying changes; work on a copy.")
''',
    ['<code>score</code> is one loop with the formula from the prompt.', 'In <code>best_single_fix</code>, try each interface and each of the two changes on a <b>copy</b> of the state.', 'Keep the change with the lowest score; return <code>None</code> if nothing beats the current score.'],
    ('connectivity', 'intuition', 'Lower the score without turning features off'),
    ['''
IFACES = {"cell": 3, "wifi": 2, "bt": 2, "usb": 1, "proj": 1, "apps": 2}
def score(state):
    return sum(r * (3 if state[k]["exposed"] else 1) * (1 if state[k]["isolated"] else 2) for k, r in IFACES.items())
def best_single_fix(state):
    return ("wifi", "unexpose")
''', '''
IFACES = {"cell": 3, "wifi": 2, "bt": 2, "usb": 1, "proj": 1, "apps": 2}
def score(state):
    return sum(r * (3 if state[k]["exposed"] else 1) * (1 if state[k]["isolated"] else 2) for k, r in IFACES.items() if state[k]["on"])
def best_single_fix(state):
    best, bs = None, score(state)
    for k in IFACES:
        state[k]["on"] = False
        if score(state) < bs:
            best, bs = (k, "unexpose"), score(state)
        state[k]["on"] = True
    return best
'''], success='Biggest win first, and no feature switched off.'),
],
questions=[
 mc('conn-q1', 'conceptual', 'What does attack-surface reduction aim for on a head unit?',
    ('Keep features; remove whatever they do not need', 'The goal is minimal exposure per feature, not fewer features.'),
    [('Switch off every wireless interface the car has', 'Customers need them; they would install insecure aftermarket boxes instead.', 'If true, the most secure car would have no Bluetooth.', ('connectivity', 'cost', 'Do not "solve" exposure by removing features')),
     ('Hide services on unusual port numbers so scanners miss them', 'The Jeep\'s service was found by an ordinary scan.', 'If true, obscurity would be protection.', ('connectivity', 'example', 'only engineers know the port')),
     ('Encrypt all traffic and leave the services as they are', 'Encryption does not stop an unauthenticated service from obeying commands.', 'If true, an encrypted channel to an open service would be safe.', ('connectivity', 'intuition', 'Does anything listen without authentication?'))]),
 mc('conn-q2', 'conceptual', 'Why must the Wi-Fi hotspot be isolated from the head unit\'s own services?',
    ("Hotspot clients are strangers' devices", 'A passenger\'s phone, or anyone who learns the password, joins that network.'),
    [('Because Wi-Fi is slower than Ethernet inside the head unit', 'Speed is irrelevant.', 'If true, a faster hotspot could share the network safely.', ('connectivity', 'intuition', 'devices on it are strangers\' phones')),
     ('Because the hotspot shares its radio with the CAN bus', 'The hotspot is IP networking, not CAN.', 'If true, hotspot clients would talk to ECUs directly.', ('ee-arch', 'intuition', 'Automotive Ethernet')),
     ('It need not be isolated if the hotspot password is long enough', 'Passengers are given the password.', 'If true, sharing the password would not matter.', ('connectivity', 'example', 'Every passenger who joins the hotspot'))]),
 mc('conn-q3', 'tradeoff', 'Which change cuts the most exposure with the least customer impact?',
    ('Discoverable only while the pairing screen is open', 'Pairing already happens on that screen, so drivers lose nothing, and the always-discoverable exposure disappears.'),
    [('Remove Bluetooth audio streaming from the head unit', 'That removes a feature customers use daily.', 'If true, removing features would be the cheapest control.', ('connectivity', 'cost', 'Do not "solve" exposure by removing features')),
     ('Ask the driver to confirm every incoming Bluetooth packet', 'Impossible to use and distracting.', 'If true, prompts could replace isolation.', ('connectivity', 'cost', 'cost the driver almost nothing')),
     ('Rename the Bluetooth device so that attackers cannot find it', 'Discovery does not depend on the name.', 'If true, renaming would hide a radio.', ('connectivity', 'intuition', 'discoverable only during pairing'))]),
 mc('conn-q4', 'applied', 'A supplier\'s production build has an unauthenticated web service on the Wi-Fi interface "for diagnostics". Which TARA scenario does it most resemble?',
    ('TS01: code execution through a reachable network service', 'It is the Jeep pattern at hotspot range.'),
    [("TS12: a previous driver's data remains on the unit after resale", 'This is about a listening service, not leftover data.', 'If true, removing the service would be a data-erasure control.', ('data-users', 'bridge', 'TS12')),
     ('TS07: an old signed software version is installed again', 'Nothing about versions here.', 'If true, rollback protection would close the service.', ('avb', 'bridge', 'TS07')),
     ('TS19: a security control fails and blanks the rear camera', 'This is missing security, not an over-eager control.', 'If true, adding authentication would harm the camera.', ('tara', 'cost', 'TS19'))]),
 num('conn-n1', 'computational', 'In the surface map, with all six features on, nothing exposed and every parser isolated, what is the score? (Reach weights: cellular 3, Wi-Fi 2, Bluetooth 2, USB 1, projection 1, apps 2.)',
     11, 0, 'Each term is reach × 1 × 1: 3 + 2 + 2 + 1 + 1 + 2 = 11.',
     [(22, 'Isolated parsers use factor 1, not 2.', ('connectivity', 'intuition', 'Is the code that reads its data isolated?')),
      (38, 'That is the starting score, before any change.', ('connectivity', 'example', 'Routine: the Bluetooth review'))],
     ('Sum the reach weights when both factors are 1.', ('connectivity', 'intuition', 'Lower the score without turning features off')), unit='points'),
 num('conn-n2', 'computational', 'Bluetooth has reach 2. It is always discoverable (×3) and its parser is not isolated (×2). After the Bluetooth review it is neither. By how many points does its contribution fall?',
     10, 0, 'From 2 × 3 × 2 = 12 to 2 × 1 × 1 = 2: a fall of 10.',
     [(12, 'That is its starting contribution; it does not fall to zero.', ('connectivity', 'example', 'drops from 12 to 2')),
      (2, 'That is its new contribution.', ('connectivity', 'example', 'drops from 12 to 2'))],
     ('Compute before and after with the formula.', ('connectivity', 'example', 'drops from 12 to 2')), unit='points'),
],
unlocksText=d('''<p>Even with a small surface, assume the head unit can be compromised. Lesson 18 is the next layer: the gateway that decides which messages from the head unit ever reach the vehicle.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L18
L.append(lesson(
id='can-gateway', part='p4', title='The CAN gateway: allowlists, direction and rate limits',
summary='Configure the gateway so the head unit can send only the few messages its features need, at the rates they need, and see what a replayed attack trace does.',
prereqs=['ee-arch', 'connectivity', 'physical-diag'], tara=['TS02', 'TS11'], sources=['nhtsa-bp', 'miller-valasek', 'iso11898', 'keen-bmw'],
widgets=['canGateway'],
bridge=d('''<p>Lesson 4 showed that a forwarding gateway adds no protection and an allowlist gateway removes paths. Here you configure one. TS02 (risk 3: a head unit under attacker control sends forged CAN messages to engine or brake ECUs) and TS11 (an unauthorised diagnostic session routed through the head unit) both stop or succeed here.</p>'''),
motivation=d('''
<p>In the Jeep chain, the last step was sending CAN messages that reached steering, brakes and engine. Once the bridge chip was reprogrammed, nothing between the head unit and those ECUs said no. A gateway with a strict rule set would have turned that last step into a dead end, even with everything before it successful. That is why NHTSA's guidance asks to segment wireless-connected ECUs from safety control systems, and why the gateway is often the single most valuable control in a car's architecture: it contains the damage of every head-unit bug that has not been found yet.</p>'''),
intuition=d('''
<p>Every CAN frame carries a <dfn data-term="CAN ID">CAN ID</dfn>, a number that identifies the kind of message (and also sets its priority on the bus). There is no sender field: an ECU decides what a frame means from its ID alone. So a gateway decides on IDs and direction:</p>
<ul><li><b>Deny by default (lesson 10)</b>: a frame from the infotainment segment is forwarded only if its ID is on the allowlist for that direction. Our head unit needs to send a climate request and a door-lock request, and to receive speed and gear. Nothing else.</li>
<li><b>Direction</b>: allowing the head unit to receive speed does not allow it to send speed.</li>
<li><b><dfn data-term="rate limit">Rate limit</dfn></b>: even an allowed ID is limited to the rate its feature needs, so an attacker cannot flood the comfort bus with door requests.</li>
<li><b>Diagnostics</b>: requests from the infotainment side to reprogram other ECUs are not forwarded (lesson 16).</li></ul>
<p>Replay the trace below against your rules. It contains normal climate and door requests from the screen, then a burst of forged brake-domain frames and a flood of door-lock frames. Watch what passes.</p>'''),
tour=['Allow every ID. How many attack frames pass?', 'Allow only the climate and door IDs. What still passes, and why can the gateway not tell those frames apart from genuine ones?', 'Add a rate limit of 2 frames per second. How many attack frames pass now, and is any genuine frame blocked?', 'Set the rate limit to 1. What happens to the climate feature?'],
selfcheck='The gateway forwards a door-lock frame with an allowed ID. Can it know whether the head unit\'s genuine software sent it? What would?',
examples=[
 ('Routine: deriving the allowlist from features', d('''<p>Start from the feature list, not from the bus database. Climate panel on screen → head unit sends climate request (ID 0x3C2) to body, at most twice per second while the user drags the slider. Door-lock button → door-lock request (0x2F1), a few per minute. Speedometer in the head unit's apps → receives speed (read only). Everything else from the infotainment segment is dropped. In the simulator: allow 0x3C2 and 0x2F1 only, rate 2 per second: 2 attack frames pass instead of 60, and one genuine door request that arrived in the middle of the flood is held back.</p>''')),
 ('Edge case: the allowed ID', d('''<p>An attacker who controls the head unit sends 0x2F1 door-lock requests. The ID is on the allowlist, so the gateway forwards them at the permitted rate. The gateway has done its job: no brake or engine frame passes, and floods are limited. It cannot do more, because a CAN frame carries no proof of origin. Knowing whether a frame is genuine needs authentication of the frame itself (lesson 19), and whether its content is plausible needs the receiving ECU's own checks (for example "do not unlock above walking speed").</p>''')),
],
mistakes=d('''Building the allowlist from "everything the head unit currently sends" during development. Allowing an ID in both directions. No rate limits. Forwarding diagnostic traffic from the infotainment side. Treating the gateway as authentication: it filters IDs, it does not prove who sent them.'''),
formal=d('''
<p><b>Guidance.</b> NHTSA (2022) [T.15]: segment wireless-connected ECUs from systems that control steering, braking and acceleration. Miller and Valasek (2015): the final step of the Jeep chain was sending CAN messages from a reprogrammed bridge chip. Keen (2018): remote diagnostic requests reached CAN in the tested BMW cars.</p>
<p><b>Rule.</b> forward(f) ⇔ (id(f), direction(f)) ∈ A ∧ rate(id(f)) ≤ R(id(f)), where A is derived from the feature list and R from each feature's real need. Everything else is dropped and counted (lesson 25 uses those counts).</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> A strict allowlist means every new head-unit feature that talks to the vehicle needs a gateway change, which slows product teams. Plan a quick, reviewed process for it rather than a broad allowlist. Rate limits set too low break features (at 1 per second the climate slider stutters); set too high they let floods through. Measure real use, add margin, and log drops. The gateway also adds a few hundred microseconds of latency, irrelevant for comfort functions.</p>'''),
cells=[
 ex('gw-ex', 'Replay a trace against your rules',
    '<p>Write <code>run(allow, rate, trace)</code>. Each frame in <code>trace</code> is <code>(t, can_id, kind)</code> sorted by time, with <code>kind</code> <code>"legit"</code> or <code>"attack"</code>. A frame passes if its ID is in <code>allow</code> and, when <code>rate &gt; 0</code>, fewer than <code>rate</code> frames with the same ID passed in the last second (times <code>t - 1 &lt; t\' &lt;= t</code>). Return a dict with counts <code>pass_legit</code>, <code>block_legit</code>, <code>pass_attack</code>, <code>block_attack</code>.</p>',
    '''
def run(allow, rate, trace):
    counts = {"pass_legit": 0, "block_legit": 0, "pass_attack": 0, "block_attack": 0}
    passed = {}   # can_id -> list of times of frames that passed
    for t, cid, kind in trace:
        ...
    return counts
''',
    '''
def run(allow, rate, trace):
    counts = {"pass_legit": 0, "block_legit": 0, "pass_attack": 0, "block_attack": 0}
    passed = {}
    for t, cid, kind in trace:
        ok = cid in allow
        if ok and rate > 0:
            recent = [x for x in passed.get(cid, []) if t - x < 1]
            passed[cid] = recent
            if len(recent) >= rate:
                ok = False
        if ok:
            passed.setdefault(cid, []).append(t)
        counts[("pass_" if ok else "block_") + kind] += 1
    return counts
''',
    '''
tr = [(i * 0.5, 0x3C2, "legit") for i in range(20)] + [(i * 2 + 0.1, 0x2F1, "legit") for i in range(4)]
tr += [(3 + i * 0.01, 0x0A5, "attack") for i in range(30)] + [(6 + i * 0.01, 0x2F1, "attack") for i in range(30)]
tr.sort()
A = {0x3C2, 0x2F1}
expect('run' in globals(), "Define run(allow, rate, trace).")
r = run({0x3C2, 0x2F1, 0x0A5}, 0, tr)
expect(r["pass_attack"] == 60, f"Allowing the brake-domain ID lets every attack frame through (60); got {r}.")
r = run(A, 0, tr)
expect(r == {"pass_legit": 24, "block_legit": 0, "pass_attack": 30, "block_attack": 30}, f"Allowlist without rate limit: the 30 forged door frames still pass; got {r}.")
r = run(A, 2, tr)
expect(r["pass_attack"] == 2, f"With rate 2, only 2 flood frames should pass; got {r}. Count only frames that PASSED in the last second.")
expect(r["block_legit"] == 1, f"With rate 2, one genuine door frame that arrives during the flood is held back; got {r}.")
r = run(A, 1, tr)
expect(r["block_legit"] == 11, f"Rate 1 is below the climate slider's real need (2 per second): 11 genuine frames are blocked; got {r}.")
''',
    ['Check the allowlist first; if the ID is not allowed the frame is blocked.', 'For the rate, keep only times within the last second: <code>t - x &lt; 1</code>.', 'Record the time only when the frame actually passes, then add 1 to the right counter.'],
    ('can-gateway', 'formal', 'forward(f)'),
    ['''
def run(allow, rate, trace):
    c = {"pass_legit": 0, "block_legit": 0, "pass_attack": 0, "block_attack": 0}
    for t, cid, kind in trace:
        c[("pass_" if cid in allow else "block_") + kind] += 1
    return c
''', '''
def run(allow, rate, trace):
    c = {"pass_legit": 0, "block_legit": 0, "pass_attack": 0, "block_attack": 0}
    seen = {}
    for t, cid, kind in trace:
        seen.setdefault(cid, []).append(t)
        recent = [x for x in seen[cid] if t - x < 1]
        ok = cid in allow and (rate == 0 or len(recent) <= rate)
        c[("pass_" if ok else "block_") + kind] += 1
    return c
'''], success='Allowlist plus measured rate limits: 2 attack frames instead of 60.'),
],
questions=[
 mc('gw-q1', 'conceptual', 'Why can a gateway not tell a forged door-lock frame from a genuine one if both use the allowed ID?',
    ('A CAN frame carries no proof of who sent it', 'Origin needs authentication of the frame itself, which is the next lesson.'),
    [('Because the gateway is too slow to read each frame in full', 'Speed is not the limit; information is.', 'If true, a faster gateway could detect forgeries.', ('can-gateway', 'example', 'a CAN frame carries no proof of origin')),
     ('It can: forged frames always use a different CAN ID', 'The attacker uses the allowed ID.', 'If true, allowlists alone would stop all forgeries.', ('can-gateway', 'example', 'Edge case: the allowed ID')),
     ('The head unit encrypts frames', 'Classic CAN frames are not encrypted.', 'If true, the gateway could not read IDs at all.', ('can-gateway', 'intuition', 'There is no sender field'))]),
 mc('gw-q2', 'conceptual', 'The head unit must display speed. Which rule is right?',
    ('Forward speed to the head unit, never from it', 'Direction matters: receiving speed is not sending speed.'),
    [('Allow the speed ID in both directions, for simplicity', 'Then a compromised head unit can inject speed frames.', 'If true, receiving and sending would be equivalent.', ('can-gateway', 'intuition', 'Direction')),
     ('Block speed entirely; the driver has a speedometer anyway', 'Navigation and apps need speed; security that breaks features is removed.', 'If true, the head unit would need no vehicle data.', ('can-gateway', 'example', 'receives speed (read only)')),
     ('Allow it in both directions, but only while parked', 'Speed matters while driving.', 'If true, navigation would stop when moving.', ('can-gateway', 'intuition', 'receive speed and gear'))]),
 mc('gw-q3', 'tradeoff', 'With a rate limit of 1 frame per second on the climate ID, what goes wrong, and what is the fix?',
    ('The climate slider stutters; measure real use and add margin', 'Limits below real need break features; set them from measurements.'),
    [('Nothing; lower limits are always safer, whatever the feature', 'They block genuine frames: 11 in the replayed trace.', 'If true, a limit of zero would be ideal.', ('can-gateway', 'cost', 'at 1 per second the climate slider stutters')),
     ('Remove the rate limit completely, since it caused a complaint', 'Then a flood of allowed IDs passes freely.', 'If true, floods of door requests would be harmless.', ('can-gateway', 'example', '2 attack frames pass instead of 60')),
     ('Ask the driver to slow down when adjusting the climate', 'The driver should not compensate for a misconfigured gateway.', 'If true, UX would be the driver\'s job.', ('can-gateway', 'cost', 'Measure real use, add margin'))]),
 mc('gw-q4', 'applied', 'How should the gateway treat a UDS reprogramming request arriving from the infotainment segment in normal operation?',
    ('Drop it: only the diagnostic port or an authenticated tester', 'This closes the head-unit-as-bridge path in TS11.'),
    [('Forward it if the head unit has proved it is genuine', 'The gateway cannot tell whether a compromised head unit is genuine.', 'If true, any genuine-looking request would be safe.', ('can-gateway', 'example', 'Forwarding diagnostic traffic')),
     ('Forward it, but at a limited rate of a few frames per second', 'One reprogramming request is enough to do harm.', 'If true, slow reprogramming would be safe.', ('can-gateway', 'intuition', 'are not forwarded')),
     ('Forward it and let the IDS decide later whether it was an attack', 'Detection after the fact does not stop reprogramming.', 'If true, detection would replace prevention.', ('why', 'intuition', 'does not by itself stop anything'))]),
 num('gw-n1', 'computational', 'Replaying the trace with only the climate and door IDs allowed and no rate limit: how many attack frames pass?',
     30, 0, 'The 30 forged brake-domain frames are blocked, but the 30 door-lock flood frames use an allowed ID and pass.',
     [(60, 'The brake-domain ID is not allowed, so those 30 are blocked.', ('can-gateway', 'intuition', 'Deny by default')),
      (0, 'The door-lock flood uses an allowed ID.', ('can-gateway', 'example', 'Edge case: the allowed ID'))],
     ('Which attack frames use an allowed ID?', ('can-gateway', 'example', 'Edge case: the allowed ID')), unit='frames'),
 num('gw-n2', 'computational', 'Same allowlist with a rate limit of 2 frames per second per ID. How many attack frames pass?',
     2, 0, 'Only the first two flood frames in each one-second window; the flood lasts 0.3 s, so 2 pass.',
     [(30, 'The rate limit applies to allowed IDs too.', ('can-gateway', 'intuition', 'Rate limit')),
      (4, 'The whole flood fits inside one second, so only one window applies.', ('can-gateway', 'example', '2 attack frames pass instead of 60'))],
     ('The flood lasts under a second.', ('can-gateway', 'example', '2 attack frames pass instead of 60')), unit='frames'),
],
unlocksText=d('''<p>The gateway filters by ID and rate but cannot prove origin. Lesson 19 adds a cryptographic tag and a freshness value to the frames themselves.</p>'''),
ahead=None,
))

from dsl import *
L = []
# ---------------------------------------------------------------- L1
L.append(lesson(
id='why', part='p1', title='Why infotainment security matters',
summary='Real incidents show how an entertainment computer became a path to the brakes, and why the fix is layered design rather than one big wall.',
prereqs=[], tara=['TS01', 'TS02'], sources=['miller-valasek', 'wired-jeep', 'checkoway2011', 'koscher2010', 'keen-bmw', 'aosp-what', 'nhtsa-bp'],
widgets=['jeepReplay'],
bridge=d('''<p>This is the starting point. You need no security background, only a rough idea that a modern car contains many small computers. By the end of this lesson you will know the vocabulary every later lesson uses and why the course builds one threat model and then adds controls to it one at a time.</p>'''),
motivation=d('''
<p>In July 2015 two researchers, Charlie Miller and Chris Valasek, showed that they could reach a 2014 Jeep Cherokee over the cellular network and, from a laptop far away, affect its engine, brakes and steering. Their white paper describes the route: the car's <dfn data-term="head unit">head unit</dfn> (the screen-and-radio computer in the dashboard, made by Harman and branded Uconnect) was reachable over Sprint's cellular network, and it left a network service listening on port 6667. That service was <i>D-Bus</i>, a message system that programs on the head unit use to talk to each other. It answered anyone who connected, without asking who they were. The researchers then reprogrammed a second chip inside the head unit, the one that connects it to the car's internal network, so that it would forward their messages. The manufacturer recalled 1.4 million vehicles.</p>
<p>The Jeep was not the first warning. In 2010 Koscher and colleagues showed that someone already on a car's internal network could override safety systems. In 2011 Checkoway and colleagues asked the harder question: can an attacker get there <i>remotely</i>? They found working remote paths through mechanics' tools, CD players, Bluetooth and the cellular radio, enough for long-distance control, tracking, listening to the cabin and theft. In 2018 Tencent's Keen Security Lab reported 14 vulnerabilities in BMW cars, with local and remote entry points, which BMW confirmed and fixed.</p>
<p>The pattern repeats: the <dfn data-term="in-vehicle infotainment">in-vehicle infotainment (IVI)</dfn> system is the most connected computer in the car, because it is where customers want new features. It is therefore the most likely first foothold. This course is about <dfn data-term="Android Automotive OS">Android Automotive OS (AAOS)</dfn>, the version of Android that runs directly on the head unit, and about protecting it so strongly that a foothold there goes nowhere, without making the system slower or harder to use.</p>'''),
intuition=d('''
<p>A car is a network of computers called <dfn data-term="ECU">electronic control units (ECUs)</dfn>. Many of them share a wired network called the <dfn data-term="CAN bus">CAN bus</dfn> (Controller Area Network). CAN was designed for reliability, not hostility: any device on a CAN bus can send any message, and receivers trust what they hear. The software inside an ECU or chip is its <dfn data-term="firmware">firmware</dfn>.</p>
<p>A <dfn data-term="vulnerability">vulnerability</dfn> is a weakness an attacker can use; an <dfn data-term="exploit">exploit</dfn> is the act (or tool) of using it. Attacks on cars are almost always a <i>chain</i> of steps, each using one weakness to reach the next place. The <dfn data-term="attack surface">attack surface</dfn> is the set of places where an attacker can start: radios, ports, files the car reads, apps it installs.</p>
<p>That chain structure is good news for defenders. You do not need a perfect wall; you need several independent places where the chain breaks, so that one mistake is not fatal. This is called <dfn data-term="defence in depth">defence in depth</dfn>. Typical breaks are: block unexpected connections, require authentication on every service, accept only firmware the manufacturer signed, and put a <dfn data-term="gateway">gateway</dfn> between the head unit and the networks that control driving that passes only an <dfn data-term="allowlist">allowlist</dfn> (an explicit list of permitted messages; everything else is refused). An <dfn data-term="intrusion detection system">intrusion detection system (IDS)</dfn> watches traffic for signs of attack and raises alerts; it helps you respond but does not by itself stop anything.</p>
<p>Use the replay below. Each control you switch on is a real, standard measure. Notice how many different single controls stop the whole chain, and notice that the IDS alone does not.</p>'''),
tour=['Leave every control off and read the five steps: this is the published chain, simplified.', 'Turn on only the <b>gateway</b> control. The attacker still owns the head unit, but cannot reach the brakes. Which damage remains possible?', 'Turn the gateway off and turn on <b>no unauthenticated service</b>. Where does the chain stop now?', 'Turn on only the <b>IDS</b>. The attack completes, with an alert. Why is detection still worth having?', 'Turn on two controls at once. If the first one had a bug, would the second still stop the attacker?'],
selfcheck='Name one step of the chain that a single software bug in the head unit cannot get past, if the right control is in place.',
examples=[
 ('Routine: count the independent breaks', d('''<p>Take the five-step chain. Controls that each block exactly one step: carrier filtering (step 1), no unauthenticated service (step 2), signed firmware on the bridge chip (step 4), gateway allowlist (step 5). Step 3 (running commands once inside) has no dedicated control in this simplified model.</p><p>So there are <b>4</b> independent places where the chain can break. If each control fails independently with probability 0.1 (say, a configuration mistake), the chance that all four fail together is 0.1<sup>4</sup> = 0.0001. One control alone leaves a 0.1 chance. That multiplication is the whole argument for defence in depth, with one honest caveat: it holds only if the failures really are independent. Four controls configured by the same person from the same spreadsheet are not independent.</p>''')),
 ('Edge case: a control that protects nothing here', d('''<p>Suppose the team adds a strong password to the head unit's settings menu. Does it break the Jeep chain? No. The attacker never touches the settings menu; they use a network service. A control only counts if it sits on the attack path. This is why the course starts every control lesson from a concrete threat: it stops effort going into controls that feel secure but block no step.</p>''')),
],
mistakes=d('''Treating the infotainment system as "not safety-relevant" because it only plays music: its connections, not its features, decide what it can reach. Relying on one perimeter control ("we have a firewall"). Counting detection as prevention. Assuming obscurity (an undocumented port) is protection: the researchers found port 6667 with an ordinary network scan.'''),
formal=d('''
<p><b>What the sources establish.</b> Miller and Valasek's 2015 paper documents the cellular path, the open D-Bus service on port 6667, the reprogrammed chip that bridges to CAN, and the 1.4-million-vehicle recall. Checkoway et al. (USENIX Security 2011) document remote entry through mechanics' tools, CD players, Bluetooth and cellular radio. Koscher et al. (IEEE S&amp;P 2010) document what an attacker on the internal network can do. Keen Security Lab (2018) documents 14 vulnerabilities in BMW cars, confirmed by the manufacturer.</p>
<p><b>Guidance.</b> The US regulator NHTSA's 2022 <i>Cybersecurity Best Practices for the Safety of Modern Vehicles</i> is guidance, not law. Among its technical practices: treat every network outside the vehicle as untrusted ([T.14]) and segment wireless-connected ECUs from the systems that control steering, braking and acceleration ([T.15]). Later lessons cover the binding rules that apply in many markets.</p>
<p><b>Principle (defence in depth).</b> If an attack needs steps <i>s</i><sub>1</sub>…<i>s</i><sub>n</sub> and independent controls block some of them, the attack succeeds only if every control on its path fails. Design so that no single bug, key leak or misconfiguration completes a chain to a safety function.</p>'''),
cost=None,
cells=[
 demo('Model the chain as data', '''
steps = ["reach head unit", "talk to open service", "run commands",
         "reprogram bridge chip", "send messages to other ECUs"]
controls = {"carrier filter": 0, "service requires authentication": 1,
            "signed firmware only": 3, "gateway allowlist": 4}

def first_block(enabled):
    """index of the first step some enabled control blocks, or None"""
    hits = [controls[c] for c in enabled]
    return min(hits) if hits else None

for enabled in [[], ["gateway allowlist"], ["signed firmware only", "gateway allowlist"]]:
    b = first_block(enabled)
    print(enabled or "no controls", "->", "attack completes" if b is None else f"stops at step {b+1}: {steps[b]}")
''', predict='With signed firmware and the gateway both on, at which step does the chain stop?'),
 ex('why-ex', 'Probability that every control fails',
    '<p>Write <code>chain_success(p_fail)</code>: given a list of independent per-control failure probabilities, return the probability that <b>all</b> of them fail (so the attack gets through). An empty list means no controls, so the attack always succeeds.</p>',
    '''
def chain_success(p_fail):
    # p_fail: list of probabilities, one per independent control
    ...
''',
    '''
def chain_success(p_fail):
    result = 1.0
    for p in p_fail:
        result *= p
    return result
''',
    '''
expect('chain_success' in globals(), "Define a function called chain_success.")
r = chain_success([])
expect(r == 1 or r == 1.0, f"With no controls the attack always succeeds, so chain_success([]) should be 1, got {r!r}.")
r = chain_success([0.1])
expect(abs(r - 0.1) < 1e-12, f"One control that fails 10% of the time lets 10% of attacks through; got {r!r}.")
r = chain_success([0.1, 0.1, 0.1, 0.1])
expect(abs(r - 0.4) > 1e-9, "You added the probabilities. All four must fail together, so multiply them.")
expect(abs(r - 0.1) > 1e-9, "You returned only one control's probability. Combine all of them.")
expect(abs(r - 1e-4) < 1e-12, f"Four independent controls that each fail 10% of the time should give 0.0001, got {r!r}.")
r = chain_success([0.5, 0.2])
expect(abs(r - 0.1) < 1e-12, f"chain_success([0.5, 0.2]) should be 0.1, got {r!r}.")
''',
    ['The attack gets through only if control 1 fails <i>and</i> control 2 fails <i>and</i> …', 'For independent events, "and" means multiply the probabilities.', 'Start with <code>result = 1.0</code> and multiply by each <code>p</code> in the list.'],
    ('why', 'example', 'Routine: count the independent breaks'),
    ['''
def chain_success(p_fail):
    return sum(p_fail) if p_fail else 1.0
''', '''
def chain_success(p_fail):
    return p_fail[0] if p_fail else 1.0
''', '''
def chain_success(p_fail):
    result = 0.0
    for p in p_fail:
        result *= p
    return result
'''], success='Four 90%-reliable independent controls let one attack in ten thousand through, if they really are independent.'),
],
questions=[
 mc('why-q1', 'conceptual', 'In the 2015 Jeep research, what first let the researchers talk to the head unit from far away?',
    ('Its cellular link, which reached an open network service', 'The paper describes reaching the Uconnect head unit over Sprint\'s cellular network and finding D-Bus listening on port 6667.'),
    [('A Bluetooth connection that the driver had accepted on the phone', 'Bluetooth was one remote path in the 2011 Checkoway study, but the Jeep research went over cellular.', 'If true, the attack would need someone near the car, yet the researchers worked from far away.', ('why', 'motivation', 'Sprint\'s cellular network')),
     ('A malicious music file on a USB stick', 'Media files are a real entry point in other research, but nobody handed the Jeep a file.', 'If true, the attacker would have to get a file into that specific car first, which is not what was reported.', ('why', 'motivation', 'Sprint\'s cellular network')),
     ('A compromised workshop diagnostic tool plugged into the car', 'Mechanics\' tools were an entry point in the 2011 study, not in the 2015 Jeep work.', 'If true, the attack would need physical access to the car at a workshop.', ('why', 'motivation', 'mechanics\' tools'))]),
 mc('why-q2', 'conceptual', 'Why is the infotainment system usually the first target, even though it does not steer or brake?',
    ('It has the most outside connections: the largest attack surface', 'Radios, ports, media and apps all land on the head unit, so it is where an attacker can most easily start a chain.'),
    [('It stores the keys that every other ECU uses to sign messages', 'Classic CAN messages are not signed at all; that is part of the problem, not the reason.', 'If true, stealing one key would be the goal; in the Jeep case no key was stolen.', ('why', 'intuition', 'any device on a CAN bus can send any message')),
     ('It runs at a higher voltage, so it can overpower other devices on the wire', 'Electrical levels have nothing to do with it; the issue is that receivers trust messages.', 'If true, the fix would be electrical, and software controls such as a gateway would not help.', ('why', 'intuition', 'receivers trust what they hear')),
     ('Rules say it has to accept every message that arrives from the internet', 'No rule requires that; guidance says to treat outside networks as untrusted.', 'If true, filtering inbound connections would be illegal, yet it is a recommended practice.', ('why', 'formal', 'treat every network outside the vehicle as untrusted'))]),
 mc('why-q3', 'applied', 'An IDS is added to the CAN bus in the replay, and nothing else. What happens to the attack?',
    ('It still completes, but an alert is raised so the team can respond', 'Detection does not block frames; it gives you evidence and time to react.'),
    [('It stops at the final step because the IDS drops the forged frames', 'A detection system watches and alerts. Dropping frames would be a blocking control such as the gateway.', 'If true, detection and prevention would be the same thing, and you would never need a gateway.', ('why', 'intuition', 'does not by itself stop anything')),
     ('It stops at the first step because the IDS also filters cellular traffic', 'The IDS in this model watches CAN, not the cellular network.', 'If true, one device could replace every other control, which is the single-wall thinking this lesson argues against.', ('why', 'intuition', 'raises alerts')),
     ('Nothing changes and no alert is raised, because IDS only works offline', 'An IDS can work in the car or in a back office; either way it raises alerts.', 'If true, detection would have no value during an attack.', ('why', 'intuition', 'watches traffic for signs of attack'))]),
 mc('why-q4', 'applied', 'A team proposes a strong PIN on the head unit\'s settings menu as their answer to the Jeep chain. What is the best review comment?',
    ('Good for other reasons, but it blocks none of the five steps', 'The attacker uses a network service and a chip, never the settings menu. A control only counts if it sits on the path.'),
    [('Excellent: any authentication anywhere on the head unit breaks the chain', 'Authentication helps only where the attacker has to pass through it.', 'If true, a password on the radio presets would stop remote attackers, which it plainly does not.', ('why', 'example', 'A control only counts if it sits on the attack path')),
     ('Reject it: PINs always annoy drivers and never add any security', 'A settings PIN can be useful against a different threat, such as a valet changing settings.', 'If true, no prompt could ever be worth its cost, which later lessons show is too strong.', ('why', 'example', 'A control only counts if it sits on the attack path')),
     ('It works only if the PIN is longer than the open service\'s port number', 'PIN length and port numbers are unrelated.', 'If true, security would depend on comparing unrelated numbers.', ('why', 'example', 'Edge case: a control that protects nothing here'))]),
 num('why-n1', 'computational', 'Three independent controls sit on an attack path. Each fails (is misconfigured or bypassed) with probability 0.05. What is the probability that the attack gets through all three? Give a decimal.',
     0.000125, 1e-9, 'All three must fail: 0.05 × 0.05 × 0.05 = 0.000125, that is 1 in 8000.',
     [(0.15, 'You added the probabilities. The attack needs every control to fail at once, so multiply.', ('why', 'example', 'chance that all four fail together')),
      (0.05, 'That is one control. With three independent controls the attacker must beat all three.', ('why', 'example', 'One control alone')),
      (0.857375, 'That is the chance that no control fails (0.95³). You want the chance that all of them fail.', ('why', 'example', 'chance that all four fail together'))],
     ('Multiply the failure probability of each control on the path.', ('why', 'example', 'chance that all four fail together')), placeholder='e.g. 0.001'),
 num('why-n2', 'recall', 'How many vehicles did the recall that followed the 2015 Jeep research affect? Give the number of vehicles.',
     1400000, 0.01, 'The researchers\' paper notes that the resulting recall affected 1.4 million vehicles.',
     [(1.4, 'You typed the number in millions. The question asks for the number of vehicles, so 1.4 million is 1,400,000 (you can type 1.4e6).', ('why', 'motivation', 'recalled 1.4 million vehicles')),
      (14, 'Fourteen is the number of vulnerabilities Keen Security Lab reported in BMW cars, a different study.', ('why', 'motivation', 'reported 14 vulnerabilities in BMW cars'))],
     ('The recall size is in the motivation of this lesson.', ('why', 'motivation', 'recalled 1.4 million vehicles')), unit='vehicles', placeholder='e.g. 2,000,000'),
],
unlocksText=d('''<p>Every control in the replay rests on a few ideas: what it means for a message to be genuine, unchanged and new, and how a key can prove who sent something. Lesson 2 builds those foundations before any control is taught. Lesson 4 then draws the car's network properly so you can see where the head unit sits.</p>'''),
ahead=None,
))

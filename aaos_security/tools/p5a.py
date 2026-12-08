from dsl import *
L = []
# ---------------------------------------------------------------- L22
L.append(lesson(
id='supply-sdl', part='p5', title='Supply chain and secure development',
summary='Know what is inside the head unit (SBOM), build security checks into everyday development so they cost minutes, and test the way attackers will.',
prereqs=['hardening', 'ota-uptane'], tara=['TS05', 'TS15'], sources=['ntia-sbom', 'nist-ssdf', 'aosp-fuzz', 'aosp-asb', 'aosp-aaos-bulletin', 'iso21434', 'unr155'],
widgets=['ciGate'],
bridge=d('''<p>Lesson 21 delivers software safely. This lesson is about the software being delivered. TS15 (risk 3: a known vulnerability in a chip supplier's software component stays unfixed in cars on the road) and TS05 (a booby-trapped media file hits a parser bug) both start long before the car is built: in what you buy, and in how you build.</p>'''),
motivation=d('''
<p>A head unit image contains Android, the chip maker's <dfn data-term="BSP">board support package (BSP)</dfn> (kernel drivers, firmware and libraries for that chip), the car maker's apps and dozens of third-party libraries. When a vulnerability is published in one of them, the first question is "are we affected, and in which cars?". Without an inventory, answering takes weeks. Meanwhile Android publishes security fixes every month, but each fix must travel through the chip maker, the head-unit supplier and the car maker before it reaches a car. This delay, the <dfn data-term="patch lag">patch lag</dfn>, is where known vulnerabilities live on in the field.</p>'''),
intuition=d('''
<p>Three habits make the difference.</p>
<p><b>1. Know what you ship.</b> A <dfn data-term="SBOM">software bill of materials (SBOM)</dfn> is a formal record of the components used to build the software and how they relate. Generate it in every build, keep it per release, and match it automatically against published vulnerabilities. Then "are we affected?" takes minutes.</p>
<p><b>2. Build security into development.</b> A <dfn data-term="secure development lifecycle">secure development lifecycle (SDL)</dfn> puts security activities into every phase: threat analysis at design, review and automated checks at each change, testing before release, and response after it. Automated checks run in <dfn data-term="continuous integration">continuous integration (CI)</dfn>, the build that runs on every change: SBOM matching, SELinux neverallow and permissive-domain checks (lesson 10), manifest lint (lesson 7), short fuzzing runs (lesson 11) and <dfn data-term="static analysis">static analysis</dfn> (tools that read code to find bug patterns without running it). Third-party apps get the same treatment at store intake: manifest lint, permission review against features, and dynamic tests.</p>
<p><b>3. Test like an attacker.</b> A <dfn data-term="penetration test">penetration test</dfn> is an authorised attempt by skilled testers to break the system, guided by the TARA. It finds the chains automated tools miss.</p>
<p>Contracts matter as much as tools: suppliers must deliver SBOMs and commit to patch timelines. Choose which CI checks to run below and see what escapes and what it costs in minutes.</p>'''),
tour=['With no checks, how many defects escape to a release?', 'Turn on only the SBOM match. Which defect type is caught, and at what cost in minutes?', 'Find the set that catches every defect type. How many minutes does it add per build?', 'Fuzzing and static analysis catch the same type here. Why might you still run both?'],
selfcheck='A new vulnerability is announced in a media library. List the steps from "announced" to "fixed in cars", and where an SBOM saves the most time.',
examples=[
 ('Routine: matching an SBOM', d('''<p>SBOM entries: <code>libexample 2.3.1</code>, <code>bt-stack 5.0.2</code>, <code>media-codec 1.9.0</code>. Advisory: <code>media-codec</code> versions below 1.9.4 are affected. The check compares each component's name and version against the advisory's affected range: <code>media-codec 1.9.0</code> is below 1.9.4, so this release is affected. The same query across every release's SBOM lists every affected car line within minutes.</p>''')),
 ('Edge case: the version that sorts wrong', d('''<p>A script compares versions as text. As strings, "1.10.0" &lt; "1.9.4" is true, because the character "1" sorts before "9". So the script reports media-codec 1.10.0, which already contains the fix, as affected, and a dashboard fills with false alarms. The opposite error happens too: as text, "10.0" &lt; "9.0", so a check "version below 10.0" misses 9.0. Compare versions as tuples of numbers, (1, 10, 0) &gt; (1, 9, 4), never as strings.</p>''')),
],
mistakes=d('''No SBOM, or one produced once for an audit and never again. Comparing versions as strings. Accepting supplier binaries without an SBOM or patch commitment. Running security tests only before the first release. Pen tests without a TARA to guide them. Long CI pipelines that teams learn to skip: keep the per-change checks to minutes and run long fuzzing jobs nightly.'''),
formal=d('''
<p><b>Sources.</b> NTIA (12 July 2021) defines an SBOM as “a formal record containing the details and supply chain relationships of various components used in building software”. NIST SP 800-218 defines the Secure Software Development Framework (SSDF) v1.1. AOSP documents fuzzing and sanitizers. Android Security Bulletins publish monthly, and a separate AAOS bulletin lists automotive fixes. ISO/SAE 21434 covers supplier management (cybersecurity interface agreements) and lifecycle activities. UN R155 7.2.2.2 (e) requires processes for testing the cybersecurity of a vehicle type, and 7.2.2.5 requires managing dependencies on suppliers.</p>
<p><b>Matching rule.</b> affected(c) ⇔ name(c) = name(advisory) ∧ version(c) ∈ affectedRange(advisory), with versions compared as numeric tuples.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> None of this touches the driver directly. Its costs are build minutes, tool licences, pen-test budgets and contract negotiation. The indirect UX benefit is large: every escaped defect becomes an emergency update, sometimes a recall, sometimes a feature disabled in the field. Keep per-change checks fast (minutes), so they are never skipped; schedule longer fuzzing overnight.</p>'''),
cells=[
 ex('sdl-ex', 'Match an SBOM against an advisory',
    '<p>Write <code>vtuple(s)</code> that turns <code>"1.10.0"</code> into <code>(1, 10, 0)</code>, and <code>affected(sbom, name, fixed_in)</code> that returns the sorted list of SBOM entries (<code>"name version"</code> strings) for component <code>name</code> whose version is lower than <code>fixed_in</code>.</p>',
    '''
def vtuple(s):
    ...
def affected(sbom, name, fixed_in):
    ...
''',
    '''
def vtuple(s):
    return tuple(int(x) for x in s.split("."))
def affected(sbom, name, fixed_in):
    out = []
    for entry in sbom:
        n, v = entry.split()
        if n == name and vtuple(v) < vtuple(fixed_in):
            out.append(entry)
    return sorted(out)
''',
    '''
S = ["libexample 2.3.1", "media-codec 1.9.0", "media-codec 1.10.0", "media-codec 1.9.10", "bt-stack 5.0.2"]
expect('vtuple' in globals() and 'affected' in globals(), "Define vtuple(s) and affected(sbom, name, fixed_in).")
expect(vtuple("1.10.0") == (1, 10, 0), f"vtuple('1.10.0') should be (1, 10, 0); got {vtuple('1.10.0')!r}.")
expect(vtuple("1.10.0") > vtuple("1.9.4"), "1.10.0 is newer than 1.9.4: compare numbers, not text.")
r = affected(S, "media-codec", "1.9.4")
expect("media-codec 1.10.0" not in r, "1.10.0 is newer than the fix 1.9.4, so it is not affected. Are you comparing strings?")
expect(r == ["media-codec 1.9.0"], f"Only 1.9.0 is below 1.9.4 (1.9.10 is above it); got {r}.")
expect(affected(S, "bt-stack", "5.0.2") == [], "A version equal to the fix is not affected.")
expect(affected(S, "nothing", "1.0") == [], "A component not in the SBOM gives no hits.")
''',
    ['<code>vtuple</code>: split on dots and convert each part with <code>int</code>.', 'For each entry, split into name and version; compare tuples, not strings.', 'Collect entries whose version tuple is below <code>vtuple(fixed_in)</code> and sort them.'],
    ('supply-sdl', 'example', 'Edge case: the version that sorts wrong'),
    ['''
def vtuple(s):
    return tuple(s.split("."))
def affected(sbom, name, fixed_in):
    return sorted(e for e in sbom if e.split()[0] == name and e.split()[1] < fixed_in)
''', '''
def vtuple(s):
    return tuple(int(x) for x in s.split("."))
def affected(sbom, name, fixed_in):
    return sorted(e for e in sbom if e.split()[0] == name)
'''], success='Numeric version comparison: the most common bug in home-made vulnerability matching, avoided.'),
],
questions=[
 mc('sdl-q1', 'conceptual', 'A vulnerability is published in a library. What does an SBOM let the car maker do quickly?',
    ('Find which releases, and so which cars, are affected', 'An SBOM turns "are we affected?" into a query.'),
    [('Fix the vulnerability automatically in every release', 'An SBOM is an inventory; fixing still needs a patch and an update.', 'If true, inventories would write code.', ('supply-sdl', 'intuition', 'formal record of the components')),
     ('Prove that the library has no other vulnerabilities', 'It lists components; it says nothing about unknown bugs.', 'If true, an SBOM would replace testing.', ('supply-sdl', 'intuition', 'Test like an attacker')),
     ('Encrypt the library inside the image', 'An SBOM does not change the image.', 'If true, inventories would provide confidentiality.', ('supply-sdl', 'intuition', 'Know what you ship'))]),
 mc('sdl-q2', 'conceptual', 'What is patch lag?',
    ('The delay before a published fix reaches cars', 'Fixes travel from Android through chip maker and suppliers to the car maker\'s update.'),
    [('The time a car takes to reboot after an update', 'That is downtime, not patch lag.', 'If true, A/B updates would remove patch lag.', ('ota-uptane', 'intuition', 'the only downtime is the reboot')),
     ('The slowdown that a patch causes at run time', 'Run-time overhead is a different cost.', 'If true, patch lag would be measured in milliseconds.', ('supply-sdl', 'motivation', 'patch lag')),
     ('The time attackers need to write a working exploit', 'That matters too, but it is not the term.', 'If true, defenders could not influence patch lag.', ('supply-sdl', 'motivation', 'must travel through the chip maker'))]),
 mc('sdl-q3', 'tradeoff', 'Developers complain the per-change CI pipeline now takes 45 minutes because of long fuzzing jobs. What is the best change?',
    ('Keep fast checks per change; move long fuzzing to nightly', 'Checks that take minutes are kept; long ones still run, just not on every change.'),
    [('Drop fuzzing entirely, since the other checks are faster', 'Fuzzing finds the memory bugs behind parser exploits.', 'If true, other checks would catch memory bugs as well.', ('hardening', 'intuition', 'Fuzzing')),
     ('Let developers skip CI whenever they are in a hurry', 'Skipped checks are the same as no checks.', 'If true, optional gates would protect releases.', ('supply-sdl', 'example', 'teams learn to skip')),
     ('Run everything only once, just before each release', 'Defects pile up and are harder to fix late.', 'If true, late testing would be as cheap as early.', ('supply-sdl', 'example', 'Running security tests only before the first release'))]),
 mc('sdl-q4', 'applied', 'Which contract clause most directly reduces TS15?',
    ('An SBOM with every release, and a patch timeline', 'Visibility plus a deadline shortens patch lag for supplier components.'),
    [('The supplier promises its code has no vulnerabilities', 'No one can promise that; it is unenforceable.', 'If true, contracts could remove bugs.', ('supply-sdl', 'intuition', 'Contracts matter as much as tools')),
     ('The supplier keeps its source code secret from everyone', 'Secrecy does not get fixes into cars.', 'If true, obscurity would close known vulnerabilities.', ('supply-sdl', 'intuition', 'commit to patch timelines')),
     ('The supplier pays for any recall caused by its code', 'Liability shifts cost but does not shorten patch lag.', 'If true, compensation would protect cars on the road.', ('supply-sdl', 'motivation', 'where known vulnerabilities live on'))]),
 num('sdl-n1', 'computational', 'In the CI simulator, which minimum number of minutes per build catches all four defect types? (Checks: SBOM 3, SELinux 2, manifest 1, fuzz 10, static analysis 6; fuzz and static analysis both catch memory bugs.)',
     12, 0, 'SBOM 3 + SELinux 2 + manifest 1 + static analysis 6 = 12 minutes (static analysis is the cheaper memory check).',
     [(16, 'You chose fuzzing (10) for memory bugs; static analysis (6) catches the same type in this model.', ('supply-sdl', 'intuition', 'static analysis')),
      (22, 'You ran both memory checks; one is enough to catch the type in this model.', ('supply-sdl', 'intuition', 'Build security into development'))],
     ('Pick the cheapest check for each defect type.', ('supply-sdl', 'intuition', 'Build security into development')), unit='minutes'),
 num('sdl-n2', 'computational', 'How many entries in <code>["media-codec 1.9.0", "media-codec 1.10.0", "media-codec 1.9.10"]</code> are affected if the fix is in 1.9.4?',
     1, 0, 'Only 1.9.0. Both 1.9.10 and 1.10.0 are newer than 1.9.4 when compared as numbers.',
     [(2, 'Compared as numbers, 1.9.10 is newer than 1.9.4.', ('supply-sdl', 'example', 'Compare versions as tuples of numbers')),
      (3, '1.10.0 and 1.9.10 are both newer than the fix.', ('supply-sdl', 'example', 'Compare versions as tuples of numbers'))],
     ('Compare (major, minor, patch) tuples.', ('supply-sdl', 'example', 'Compare versions as tuples of numbers')), unit='entries'),
],
unlocksText=d('''<p>Lesson 23 turns from security to privacy: which personal data the head unit collects, where it goes, and how to design data flows that a driver would agree to.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L23
L.append(lesson(
id='privacy', part='p5', title='Privacy by design: mapping and minimising data flows',
summary='List every flow of personal data out of the car, give each a purpose and a legal basis, and send less: coarser, shorter, aggregated, or not at all.',
prereqs=['connectivity', 'data-users', 'vhal'], tara=['TS03', 'TS12'], sources=['gdpr', 'edpb-cv', 'unr155', 'android-vpids'],
widgets=['dataFlowMapper'],
bridge=d('''<p>Lesson 9 limited which apps may read speed and location; lesson 15 kept each driver's data in their own profile; lesson 17 mapped every connection. Privacy asks the next question: of the data that legitimately leaves the car, what is necessary? TS03 (risk 4, the highest in the table: an app reads precise location and speed without a valid purpose or consent) and TS12 (a previous driver's data remains after resale) are privacy threats.</p>'''),
motivation=d('''
<p>A connected car produces a detailed diary: where it went, when, how fast, who was called, what was asked of the voice assistant. Much of that is useful for features (navigation, traffic, breakdown help), and much of it would never be needed if flows were designed carefully. In the EU, the General Data Protection Regulation requires data protection by design and by default, and the European Data Protection Board has published guidelines specifically on connected vehicles. UN R155 itself requires that monitoring of vehicles respect the privacy rights of owners and drivers, particularly with respect to consent. Privacy failures are also security failures: data that was never collected cannot be stolen from a server.</p>'''),
intuition=d('''
<p>Personal data (lesson 6) is any information about an identifiable person; a vehicle's location history is personal data of its driver. For each flow of personal data ask:</p>
<ol><li><b>Purpose.</b> Which feature needs it? A flow with no stated purpose should not exist. This is <dfn data-term="purpose limitation">purpose limitation</dfn>.</li>
<li><b>Legal basis.</b> On what basis is it processed? For sensitive, non-essential flows that is often <dfn data-term="consent">consent</dfn>: a free, specific, informed choice the driver can withdraw, recorded so it can be shown.</li>
<li><b>Minimisation.</b> Can the feature work with less? Coarser location, shorter retention, aggregation, processing on the device. This is <dfn data-term="data minimisation">data minimisation</dfn>.</li></ol>
<p>The method is a <dfn data-term="data-flow map">data-flow map</dfn>: every data item, its destination, its purpose, its basis and its form. Applying it from the first design sketch is <dfn data-term="privacy by design">privacy by design</dfn>. Build the map below and fix each issue it reports.</p>'''),
tour=['Read the issues for the default flows. Which flow has no purpose at all?', 'Give the insurance flow a purpose. What issue remains, and what would fix it?', 'Mark the traffic flow as minimised. What does "minimised" mean for traffic data in practice?', 'Change the voice flow\'s destination to on-device. Which issues disappear, and why?'],
selfcheck='A traffic service needs to know where congestion is. Does it need to know which car is where?',
examples=[
 ('Routine: the traffic flow', d('''<p>Data: GPS position and speed. Purpose: live traffic. Basis: the driver enabled connected navigation. Minimisation: send positions only while navigation is active, rounded to road segments, with a rotating identifier instead of the VIN, and delete after 24 hours on the server. The feature works the same; the data is no longer a precise diary of one identified car.</p>''')),
 ('Edge case: the app that asked for everything', d('''<p>A third-party fuel-price app requests precise location and vehicle speed. Its feature, "cheap fuel near me", needs coarse location when the app is open. It does not need speed at all. This is TS03 in practice: the platform's permission model allowed the request; the privacy review should have refused it. The store review (lesson 22) checks requested permissions against stated features, and the platform keeps precise location behind a dangerous permission the driver must grant.</p>''')),
],
mistakes=d('''Collecting "in case it is useful later". Using the VIN as an identifier in every flow. Treating a long terms-of-service text as consent. No retention limits. Forgetting data shared with suppliers and their sub-processors. Forgetting that the previous owner\'s data is also a flow, to the next owner (TS12).'''),
formal=d('''
<p><b>GDPR (Regulation (EU) 2016/679), Article 25:</b> data protection by design and by default: the controller implements appropriate technical and organisational measures, such as pseudonymisation, designed to implement data-protection principles such as data minimisation. <b>EDPB Guidelines 01/2020</b> address personal data in connected vehicles and mobility applications. <b>UN R155 7.2.2.4:</b> the capability to analyse and detect attacks from vehicle data and logs must respect the privacy rights of car owners or drivers, particularly with respect to consent. We paraphrase; this is not legal advice, and other markets have their own laws.</p>
<p><b>Rule used by the mapper.</b> Each flow leaving the car must have a purpose; a sensitive flow leaving the car must have a recorded basis such as consent; and each flow leaving the car should be minimised.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Minimisation sometimes reduces what analytics teams can learn, and consent screens add friction if overused. Ask for consent only for genuinely optional flows, in context (when the driver turns on the feature), while parked, and make withdrawal one tap away. Processing on the device costs compute in the head unit but often improves latency. Rotating identifiers cost some backend complexity. The benefit: less data to protect, smaller breach impact, and drivers who trust the features enough to use them.</p>'''),
cells=[
 ex('privacy-ex', 'Find the issues in a data-flow map',
    '<p>Each flow is a dict with <code>data</code>, <code>dest</code>, <code>purpose</code> (string, may be empty), <code>sensitive</code>, <code>consent</code> and <code>minimised</code> (booleans). Write <code>issues(flows)</code> returning a list of <code>(data, problem)</code> tuples, where <code>problem</code> is <code>"no purpose"</code>, <code>"no consent"</code> (sensitive data leaves the car without consent) or <code>"not minimised"</code> (a flow leaving the car is not minimised). Flows with <code>dest == "on-device"</code> do not leave the car.</p>',
    '''
def issues(flows):
    out = []
    for f in flows:
        ...
    return out
''',
    '''
def issues(flows):
    out = []
    for f in flows:
        leaves = f["dest"] != "on-device"
        if not f["purpose"]:
            out.append((f["data"], "no purpose"))
        if f["sensitive"] and leaves and not f["consent"]:
            out.append((f["data"], "no consent"))
        if leaves and not f["minimised"]:
            out.append((f["data"], "not minimised"))
    return out
''',
    '''
F = [dict(data="location", dest="traffic server", purpose="live traffic", sensitive=True, consent=True, minimised=True),
     dict(data="driving style", dest="insurer", purpose="", sensitive=True, consent=False, minimised=False),
     dict(data="voice", dest="on-device", purpose="voice commands", sensitive=True, consent=False, minimised=False)]
expect('issues' in globals(), "Define issues(flows).")
r = issues(F)
expect(("driving style", "no purpose") in r, "The insurer flow has no stated purpose.")
expect(("driving style", "no consent") in r, "Sensitive data goes to the insurer without consent.")
expect(("driving style", "not minimised") in r, "The insurer flow is not minimised.")
expect(not any(d == "voice" for d, _ in r), "Voice processed on the device does not leave the car: no consent or minimisation issue for this rule.")
expect(not any(d == "location" for d, _ in r), "The traffic flow has a purpose, consent and minimisation: no issues.")
expect(len(r) == 3, f"Expected exactly 3 issues; got {r}.")
''',
    ['Compute <code>leaves = f["dest"] != "on-device"</code> once per flow.', 'Three independent checks, each appending a tuple.', 'Consent and minimisation only matter when the data leaves the car.'],
    ('privacy', 'formal', 'Rule used by the mapper'),
    ['''
def issues(flows):
    out = []
    for f in flows:
        if not f["purpose"]: out.append((f["data"], "no purpose"))
        if f["sensitive"] and not f["consent"]: out.append((f["data"], "no consent"))
        if not f["minimised"]: out.append((f["data"], "not minimised"))
    return out
''', '''
def issues(flows):
    return [(f["data"], "no purpose") for f in flows if not f["purpose"]]
'''], success='Purpose, basis and minimisation, checked for every flow that leaves the car.'),
],
questions=[
 mc('privacy-q1', 'conceptual', 'A flow of personal data has no feature that needs it. What does privacy by design say?',
    ('It should not exist: no purpose, no flow', 'Purpose limitation: no purpose, no flow.'),
    [('Keep it, but encrypted', 'Encryption protects data in transit; it does not justify collecting it.', 'If true, any collection would be fine once encrypted.', ('privacy', 'intuition', 'A flow with no stated purpose should not exist')),
     ('Keep it if the terms of service mention data collection', 'A long legal text is not a purpose or a valid consent.', 'If true, terms of service would justify any flow.', ('privacy', 'example', 'Treating a long terms-of-service text as consent')),
     ('Keep it for a year, then decide whether it is useful', 'Collecting "in case" is the mistake.', 'If true, collection would precede purpose.', ('privacy', 'example', 'Collecting "in case it is useful later"'))]),
 mc('privacy-q2', 'conceptual', 'Which change minimises a live-traffic flow without breaking the feature?',
    ('Road segments, only while navigating, rotating ID, short retention', 'Same feature, much less identifiable data.'),
    [('Send precise GPS every second with the VIN, and keep it forever', 'That is the maximal diary.', 'If true, more precision would be needed for traffic.', ('privacy', 'example', 'Routine: the traffic flow')),
     ('Stop sending positions entirely, even while navigating', 'Then live traffic does not work.', 'If true, minimisation would mean removing features.', ('privacy', 'cost', 'The benefit')),
     ('Ask for consent every time the car starts, before every trip', 'Repeated prompts are friction, not minimisation.', 'If true, prompts would reduce data.', ('privacy', 'cost', 'Ask for consent only for genuinely optional flows'))]),
 mc('privacy-q3', 'tradeoff', 'Analytics wants the full trip history of every car "to improve products". What is the best answer?',
    ('Aggregated statistics; opt-in consent for detail', 'Product insight is possible without a diary of every driver.'),
    [('Collect it all; analytics is a legitimate business interest', 'Detailed trip histories are highly sensitive; the purpose must justify the detail.', 'If true, any business purpose would justify any data.', ('privacy', 'intuition', 'Can the feature work with less?')),
     ('Refuse all analytics, aggregated or not', 'Aggregated statistics can be designed privately.', 'If true, no product data could ever be used.', ('privacy', 'cost', 'Minimisation sometimes reduces what analytics teams can learn')),
     ('Collect it, but only from guest users of the car', 'Guests are people too, and often unaware.', 'If true, guest data would not be personal.', ('privacy', 'intuition', 'Personal data'))]),
 mc('privacy-q4', 'applied', 'Which UN R155 paragraph ties vehicle monitoring to drivers\' privacy rights?',
    ('7.2.2.4, on monitoring that respects privacy', 'Monitoring is required, but not at the expense of privacy.'),
    [('7.2.2.1, which lists development, production and post-production', 'That paragraph is about lifecycle phases.', 'If true, phases would govern privacy.', ('tara', 'formal', 'covering development, production and post-production')),
     ('6.7, on how long the CSMS certificate is valid', 'That is about how long a CSMS certificate is valid.', 'If true, privacy would expire with the certificate.', ('privacy', 'formal', 'UN R155 7.2.2.4')),
     ('None; R155 does not mention privacy anywhere', 'It does, in 7.2.2.4.', 'If true, monitoring could ignore consent.', ('privacy', 'motivation', 'particularly with respect to consent'))]),
 num('privacy-n1', 'computational', 'In the exercise map, how many issues does the insurer flow have?',
     3, 0, 'No purpose, sensitive data without consent, and not minimised.',
     [(2, 'Count purpose, consent and minimisation.', ('privacy', 'formal', 'Rule used by the mapper')),
      (1, 'All three checks fail for that flow.', ('privacy', 'formal', 'Rule used by the mapper'))],
     ('Apply the three rules to that flow.', ('privacy', 'formal', 'Rule used by the mapper')), unit='issues'),
 num('privacy-n2', 'computational', 'A car sends its position once per second while driving 1 hour a day. With the traffic flow minimised to one position every 10 seconds, only while navigating (20 minutes a day), how many positions per day are sent?',
     120, 0, '20 minutes = 1,200 seconds ÷ 10 = 120 positions, instead of 3,600.',
     [(3600, 'That is the unminimised flow.', ('privacy', 'example', 'Routine: the traffic flow')),
      (360, 'Only while navigating: 20 minutes, not the whole hour.', ('privacy', 'example', 'only while navigation is active'))],
     ('Seconds of navigation ÷ interval.', ('privacy', 'example', 'only while navigation is active')), unit='positions'),
],
unlocksText=d('''<p>Lesson 24 covers what happens when, despite everything, a vulnerability is found: how to rate it, how fast to fix it, and how to tell people.</p>'''),
ahead=None,
))

from dsl import *
L = []
CVSS_STARTER_W = '''
AV = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2}
AC = {"L": 0.77, "H": 0.44}
UI = {"N": 0.85, "R": 0.62}
CIA = {"H": 0.56, "L": 0.22, "N": 0.0}
PR = {"U": {"N": 0.85, "L": 0.62, "H": 0.27}, "C": {"N": 0.85, "L": 0.68, "H": 0.5}}
'''
# ---------------------------------------------------------------- L24
L.append(lesson(
id='vuln-mgmt', part='p5', title='Vulnerability management and disclosure',
summary='Receive reports, rate them with CVSS and your TARA, fix them in a time that matches the risk, and tell the people who need to know.',
prereqs=['supply-sdl', 'ota-uptane', 'tara'], tara=['TS14', 'TS15', 'TS18'], sources=['cvss31', 'aosp-asb', 'aosp-aaos-bulletin', 'nhtsa-bp', 'iso21434', 'unr155', 'nvd-blueborne', 'nvd-stagefright', 'autoisac-bp'],
widgets=['cvssCalc'],
bridge=d('''<p>Lesson 22 gave you an SBOM that says where each component is. This lesson is the process that uses it when a vulnerability arrives: from a researcher's email, from the monthly Android bulletin, or from your own testing. TS14 (a nearby attacker uses a bug in the Bluetooth software, risk 3), TS15 (an unfixed supplier component, risk 3) and TS18 (a fleet-wide attack campaign goes undetected for months, risk 3) are all about time: how long a known problem stays open.</p>'''),
motivation=d('''
<p>Every head unit will have vulnerabilities after it ships. What separates a manageable bug from a recall is process: how quickly you learn about it, how well you judge its urgency for your cars, and how quickly a fix reaches them. Android helps with the first step: the Android Security Bulletins are published on the first Monday of each month (the next working day if that Monday is a holiday), and an Android Automotive OS Update Bulletin lists fixes for automotive devices. Researchers help too, if you make it easy for them to report to you. NHTSA's best practices recommend that manufacturers create vulnerability reporting policies and mechanisms [G.27].</p>'''),
intuition=d('''
<p>The process has four steps.</p>
<p><b>1. Receive.</b> Monitor bulletins and vulnerability databases (the US National Vulnerability Database, NVD, lists CVEs with scores), supplier advisories, and your own reporting channel. The team that runs this is the <dfn data-term="PSIRT">product security incident response team (PSIRT)</dfn>.</p>
<p><b>2. Rate.</b> The <dfn data-term="CVSS">Common Vulnerability Scoring System (CVSS)</dfn> gives a base score from 0 to 10 from eight properties of the vulnerability itself: how it is reached (attack vector: network, adjacent, local, physical), how complex it is, what privileges and user interaction it needs, whether it affects other components (scope), and its impact on confidentiality, integrity and availability. The base score is generic. Your TARA decides what it means for your car: the same library bug is critical in the media parser that handles USB files and irrelevant in a component that never sees outside input.</p>
<p><b>3. Fix.</b> Set fix deadlines by risk, not by habit. Use the SBOM to find affected releases, and the OTA pipeline (lesson 21) to ship. When a fix will take time, a <dfn data-term="mitigation">mitigation</dfn> can reduce risk now: disabling a feature remotely, tightening a firewall rule, rotating a key.</p>
<p><b>4. Disclose.</b> <dfn data-term="coordinated disclosure">Coordinated vulnerability disclosure</dfn> means the reporter and the vendor agree on when details become public, normally after a fix is available, and the vendor credits the reporter. Share information with the industry through the Auto-ISAC.</p>
<p>Use the calculator below on two published Android vulnerabilities from earlier lessons: Stagefright (a malformed MP4, lesson 11) and a BlueBorne Bluetooth bug (lesson 17).</p>'''),
tour=['Set Network / Low / None / None / Unchanged / High / High / High. What score and severity do you get?', 'Change the attack vector to Adjacent, as for Bluetooth. How much does the score drop?', 'Change it to Physical (a USB port). Is the vulnerability now unimportant for a car?', 'Set Scope to Changed. When is that the right choice for a head unit bug?'],
selfcheck='Two bugs score 7.8. One is in the USB media parser; the other is in a debugging tool that is not in production builds. Which do you fix first, and which artefact told you?',
examples=[
 ('Routine: computing a base score', d('''<p>Vector <code>AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H</code>. Impact sub-score: ISS = 1 − (1 − 0.56)³ = 0.9148; impact = 6.42 × 0.9148 = 5.873. Exploitability = 8.22 × 0.85 × 0.77 × 0.85 × 0.85 = 3.887. Base = Roundup(min(5.873 + 3.887, 10)) = Roundup(9.760) = 9.8: <b>Critical</b>.</p>''')),
 ('Edge case: rounding up, not to nearest', d('''<p>Vector <code>AV:N/AC:L/PR:N/UI:R/S:U/C:H/I:N/A:N</code>. Impact = 6.42 × 0.56 = 3.595; exploitability = 8.22 × 0.85 × 0.77 × 0.85 × 0.62 = 2.835. Sum 6.430. CVSS rounds <b>up</b> to one decimal: 6.5, not 6.4. A tool that uses ordinary rounding produces scores that disagree with the published ones.</p>''')),
],
mistakes=d('''Treating the CVSS base score as the priority without the TARA context. Using normal rounding in a home-made calculator. Ignoring a "physical" bug in a car that is parked in public every day. No public way for researchers to report. Threatening researchers instead of fixing the bug. Waiting for the next scheduled release when a mitigation could be deployed now.'''),
formal=d('''
<p><b>CVSS v3.1 base score (FIRST specification, section 7).</b> ISS = 1 − (1 − C)(1 − I)(1 − A). If scope is unchanged, Impact = 6.42 × ISS; if changed, Impact = 7.52 × (ISS − 0.029) − 3.25 × (ISS − 0.02)<sup>15</sup>. Exploitability = 8.22 × AV × AC × PR × UI. If Impact ≤ 0 the score is 0; otherwise unchanged scope gives Roundup(min(Impact + Exploitability, 10)) and changed scope gives Roundup(min(1.08 × (Impact + Exploitability), 10)). Roundup returns the smallest one-decimal number ≥ its input; Appendix A gives an integer-based version that avoids floating-point error. Severity: 0 None, 0.1–3.9 Low, 4.0–6.9 Medium, 7.0–8.9 High, 9.0–10.0 Critical.</p>
<p><b>Process sources.</b> UN R155 7.2.2.3: threats and vulnerabilities requiring a response are mitigated within a reasonable timeframe. ISO/SAE 21434 requires rules for vulnerability disclosure, and NHTSA (2022) notes ISO/IEC 29147 can specify them. NHTSA [G.27] recommends vulnerability reporting policies; [G.28] an incident response process.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Running a PSIRT costs people and on-call time. Frequent updates cost bandwidth and the driver's attention; A/B updates and batching non-urgent fixes into monthly releases keep that small. Remote mitigations such as disabling a feature cost functionality, so prefer the narrowest one (block one file type, not all media) and remove it when the fix lands. The cost of not doing this is measured in recalls.</p>'''),
cells=[
 ex('cvss-ex', 'Implement the CVSS v3.1 base score',
    '<p>Using the weight tables provided, write <code>roundup(x)</code> following Appendix A (integer arithmetic) and <code>cvss(v)</code> for a dict like <code>{"AV":"N","AC":"L","PR":"N","UI":"N","S":"U","C":"H","I":"H","A":"H"}</code>.</p>',
    'import math' + CVSS_STARTER_W + '''
def roundup(x):
    ...
def cvss(v):
    ...
''',
    'import math' + CVSS_STARTER_W + '''
def roundup(x):
    i = round(x * 100000)
    if i % 10000 == 0:
        return i / 100000.0
    return (math.floor(i / 10000) + 1) / 10.0
def cvss(v):
    iss = 1 - (1 - CIA[v["C"]]) * (1 - CIA[v["I"]]) * (1 - CIA[v["A"]])
    if v["S"] == "U":
        impact = 6.42 * iss
    else:
        impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15
    expl = 8.22 * AV[v["AV"]] * AC[v["AC"]] * PR[v["S"]][v["PR"]] * UI[v["UI"]]
    if impact <= 0:
        return 0.0
    if v["S"] == "U":
        return roundup(min(impact + expl, 10))
    return roundup(min(1.08 * (impact + expl), 10))
''',
    '''
def V(s): return dict(kv.split(":") for kv in s.split("/"))
expect('cvss' in globals() and 'roundup' in globals(), "Define roundup(x) and cvss(v).")
expect(roundup(4.02) == 4.1 and roundup(4.0) == 4.0, "Roundup(4.02) is 4.1 and Roundup(4.00) is 4.0 (specification, Appendix A).")
expect(cvss(V("AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H")) == 9.8, f"The classic critical vector should score 9.8; got {cvss(V('AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H'))}.")
expect(cvss(V("AV:N/AC:L/PR:N/UI:R/S:U/C:H/I:N/A:N")) == 6.5, "Sum 6.430 must round UP to 6.5, not to nearest.")
expect(cvss(V("AV:A/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H")) == 9.6, "With scope changed, use the 7.52 formula, the scope-changed PR table and the 1.08 factor: expected 9.6.")
expect(cvss(V("AV:P/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H")) == 6.8, "Physical attack vector weight is 0.2: expected 6.8.")
expect(cvss(V("AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:N")) == 0, "No impact means a score of 0.")
expect(cvss(V("AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H")) == 9.9, "PR:L with scope changed weighs 0.68, not 0.62: use the scope-changed PR table (expected 9.9).")
expect(cvss(V("AV:N/AC:L/PR:H/UI:N/S:C/C:H/I:H/A:H")) == 9.1, "PR:H with scope changed weighs 0.50, not 0.27 (expected 9.1).")
expect(roundup(4.000000000000001) == 4.0, "Floating-point noise must not push 4.000000000000001 up to 4.1: use the integer method of Appendix A.")
''',
    ['ISS first, then impact (two formulas by scope), then exploitability.', 'PR depends on scope: use <code>PR[v["S"]][v["PR"]]</code>.', '<code>roundup</code>: multiply by 100000 and round to an integer; if divisible by 10000 return it /100000, else floor(i/10000)+1, divided by 10.'],
    ('vuln-mgmt', 'formal', 'CVSS v3.1 base score'),
    ['import math' + CVSS_STARTER_W + '''
def roundup(x):
    i = round(x * 100000)
    return i / 100000.0 if i % 10000 == 0 else (math.floor(i / 10000) + 1) / 10.0
def cvss(v):
    iss = 1 - (1 - CIA[v["C"]]) * (1 - CIA[v["I"]]) * (1 - CIA[v["A"]])
    impact = 6.42 * iss if v["S"] == "U" else 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15
    expl = 8.22 * AV[v["AV"]] * AC[v["AC"]] * PR["U"][v["PR"]] * UI[v["UI"]]
    if impact <= 0: return 0.0
    return roundup(min(impact + expl, 10)) if v["S"] == "U" else roundup(min(1.08 * (impact + expl), 10))
''', 'import math' + CVSS_STARTER_W + '''
def roundup(x):
    return round(x, 1)
def cvss(v):
    iss = 1 - (1 - CIA[v["C"]]) * (1 - CIA[v["I"]]) * (1 - CIA[v["A"]])
    impact = 6.42 * iss if v["S"] == "U" else 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15
    expl = 8.22 * AV[v["AV"]] * AC[v["AC"]] * PR[v["S"]][v["PR"]] * UI[v["UI"]]
    if impact <= 0: return 0.0
    return roundup(min(impact + expl, 10)) if v["S"] == "U" else roundup(min(1.08 * (impact + expl), 10))
''', 'import math' + CVSS_STARTER_W + '''
def roundup(x):
    i = round(x * 100000)
    return i / 100000.0 if i % 10000 == 0 else (math.floor(i / 10000) + 1) / 10.0
def cvss(v):
    iss = 1 - (1 - CIA[v["C"]]) * (1 - CIA[v["I"]]) * (1 - CIA[v["A"]])
    impact = 6.42 * iss
    expl = 8.22 * AV[v["AV"]] * AC[v["AC"]] * PR["U"][v["PR"]] * UI[v["UI"]]
    if impact <= 0: return 0.0
    return roundup(min(impact + expl, 10))
'''], success='Your calculator agrees with the specification, including its rounding.'),
],
questions=[
 mc('vuln-q1', 'conceptual', 'When are the Android Security Bulletins published?',
    ('The first Monday of each month, or the next working day', 'The AOSP bulletin page states this schedule.'),
    [('Whenever a fix is ready, with no schedule at all', 'They follow a monthly schedule.', 'If true, car makers could not plan monthly patch work.', ('vuln-mgmt', 'motivation', 'first Monday of each month')),
     ('Once a year, together with each major Android release', 'Security fixes are monthly, separate from major releases.', 'If true, fixes would wait up to a year.', ('vuln-mgmt', 'motivation', 'first Monday of each month')),
     ('Only for phones, never for automotive devices', 'There is also an Android Automotive OS Update Bulletin.', 'If true, AAOS would have no bulletin.', ('vuln-mgmt', 'motivation', 'Android Automotive OS Update Bulletin'))]),
 mc('vuln-q2', 'conceptual', 'Why is the CVSS base score not enough to set priorities in a car?',
    ('It is generic; the TARA says what it means in your car', 'The same component can be exposed or unreachable depending on the car.'),
    [('Because CVSS is only defined for web servers and browsers', 'CVSS is used for all kinds of software, including Android.', 'If true, NVD would not score Android CVEs.', ('vuln-mgmt', 'intuition', 'The base score is generic')),
     ('Because base scores are chosen at random by each vendor', 'They follow published equations.', 'If true, two calculators would disagree.', ('vuln-mgmt', 'formal', 'CVSS v3.1 base score')),
     ('Because cars must use a different scale by law', 'No such legal scale exists in the sources here.', 'If true, R155 would define a score.', ('vuln-mgmt', 'formal', 'within a reasonable timeframe'))]),
 mc('vuln-q3', 'tradeoff', 'A critical bug in the USB media parser is reported; the fix needs six weeks of testing. What is the best interim step?',
    ('A narrow mitigation now, removed when the fix ships', 'Risk falls today at a small, temporary feature cost.'),
    [('Disable all media playback until the fix has shipped', 'Much broader than needed; drivers lose a core feature.', 'If true, the widest mitigation would always be best.', ('vuln-mgmt', 'cost', 'prefer the narrowest one')),
     ('Do nothing for six weeks; the fix is coming anyway', 'The car stays exposed for six weeks.', 'If true, known critical bugs could wait.', ('vuln-mgmt', 'example', 'Waiting for the next scheduled release')),
     ('Ask the researcher never to publish the vulnerability', 'Disclosure is coordinated, not suppressed.', 'If true, silence would fix vulnerabilities.', ('vuln-mgmt', 'intuition', 'Coordinated vulnerability disclosure'))]),
 mc('vuln-q4', 'applied', 'What does coordinated disclosure mean?',
    ('Reporter and vendor agree when details go public', 'It balances fixing time against the public\'s right to know.'),
    [('The vendor never discloses anything about the bug', 'That is non-disclosure.', 'If true, customers would never learn about fixed risks.', ('vuln-mgmt', 'intuition', 'Coordinated vulnerability disclosure')),
     ('The researcher publishes all details immediately', 'That is full, uncoordinated disclosure.', 'If true, cars would be exposed before a fix exists.', ('vuln-mgmt', 'intuition', 'normally after a fix is available')),
     ('Every vendor publishes on the same day each year', 'Coordination is per vulnerability.', 'If true, disclosure would be a calendar event.', ('vuln-mgmt', 'intuition', 'agree on when details become public'))]),
 num('vuln-n1', 'computational', 'What is the CVSS v3.1 base score of <code>AV:A/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H</code> (an adjacent-network bug, such as over Bluetooth)?',
     8.8, 0.005, 'Impact 5.873; exploitability 8.22 × 0.62 × 0.77 × 0.85 × 0.85 = 2.835; sum 8.708, rounded up to 8.8.',
     [(9.8, 'That is the Network vector; Adjacent weighs 0.62.', ('vuln-mgmt', 'formal', 'Exploitability = 8.22')),
      (8.7, 'CVSS rounds up: 8.708 becomes 8.8.', ('vuln-mgmt', 'example', 'rounding up, not to nearest'))],
     ('Impact + exploitability, then Roundup.', ('vuln-mgmt', 'formal', 'CVSS v3.1 base score')), placeholder='e.g. 7.5'),
 num('vuln-n2', 'computational', 'Suppose a bulletin is published on Monday 7 December 2026. A supplier needs 30 days to integrate fixes and the car maker 21 more to test and ship OTA. How many days after publication does the fix reach cars?',
     51, 0, '30 + 21 = 51 days of patch lag; the SBOM and pre-agreed timelines are how you shorten it.',
     [(30, 'Add the car maker\'s testing time.', ('supply-sdl', 'motivation', 'patch lag')),
      (21, 'Add the supplier\'s integration time.', ('supply-sdl', 'motivation', 'patch lag'))],
     ('Add the stages.', ('supply-sdl', 'motivation', 'patch lag')), unit='days'),
],
unlocksText=d('''<p>Lesson 25 is about the vulnerabilities and attacks nobody reports: detecting them in the fleet, and keeping logs good enough to investigate them.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L25
L.append(lesson(
id='ids-vsoc', part='p5', title='Intrusion detection, logging and forensics',
summary='Detect attacks the other layers missed, set alarm thresholds that a fleet can live with, and keep logs that can reconstruct what happened.',
prereqs=['can-gateway', 'vuln-mgmt', 'privacy'], tara=['TS02', 'TS18'], sources=['cho-cids', 'nhtsa-bp', 'nist-80061', 'unr155', 'iso21434', 'nist-fips198'],
widgets=['idsRoc'],
bridge=d('''<p>Lesson 18 blocked CAN messages the head unit should never send, and lesson 19 authenticated those it may send. Some attacks still get through, or try. TS02 (a head unit under attacker control sends forged CAN messages, risk 3) and TS18 (a fleet-wide attack campaign goes undetected for months, risk 3) need detection. Lesson 1 introduced IDS; this lesson makes it work at fleet scale.</p>'''),
motivation=d('''
<p>Prevention is never complete, so a defence in depth needs a way to notice failures. NHTSA's 2022 best practices recommend logs sufficient to reveal the nature of an attack and support event reconstruction [T.12], aggregated across vehicles and reviewed for trends [T.13]. UN R155 requires monitoring that is continual and includes vehicles after first registration (7.2.2.4), and processes to provide data that supports analysis of attempted or successful attacks (7.2.2.2 (h)). The hard part is not raising alarms; it is raising few enough false ones that people still read them.</p>'''),
intuition=d('''
<p>Most CAN messages are sent periodically: a speed message every 10 ms, for example. An injected message arrives between the regular ones and disturbs that rhythm. A simple <dfn data-term="anomaly detection">anomaly detector</dfn> learns the normal interval and its jitter (standard deviation σ) and raises an alarm when an interval is more than kσ away from normal. A <dfn data-term="signature detection">signature detector</dfn> instead looks for known bad patterns; it misses new attacks but rarely false-alarms.</p>
<p>Two rates describe a detector: the <dfn data-term="true positive rate">true positive rate (TPR)</dfn>, the fraction of attacks it flags, and the <dfn data-term="false positive rate">false positive rate (FPR)</dfn>, the fraction of normal messages it flags. Raising k lowers both. Plotting one against the other gives the <dfn data-term="ROC curve">ROC curve</dfn>.</p>
<p>Here is the fleet problem. A car sees about 864,000 speed messages a day (10 per second). With k = 3, FPR is 0.27 %, so one car produces about 2,300 false alarms a day, and 100,000 cars produce hundreds of millions. Detectors therefore aggregate (alarm only when several anomalies occur together, as the CUSUM method used by Cho and Shin's clock-based IDS does) and report summaries to a <dfn data-term="VSOC">vehicle security operations centre (VSOC)</dfn>, where analysts correlate events across the fleet. Move the slider below and watch the false alarms per day.</p>
<p><b>Logs for forensics.</b> <dfn data-term="forensics">Forensics</dfn> reconstructs what happened after an incident. Logs need accurate timestamps, protection against tampering, retention long enough for investigation, and privacy limits (lesson 23). A simple tamper-evidence technique is a <dfn data-term="hash chain">hash chain</dfn>: each entry's MAC covers the previous entry's MAC, so deleting or editing an entry breaks every later link.</p>'''),
tour=['At k = 3σ, read the false alarms per day for 100,000 cars. Could a team of analysts read them?', 'Raise k to 5σ. What happens to the detection rate?', 'Increase the timing shift caused by injection. Why does detection get easier?', 'Find a k where detection is above 50 % with the default shift. What does the fleet false-alarm count say about per-message alarms?', 'Switch the alarm action to Block at k = 3σ. How many legitimate frames would each car lose per hour, and what would drivers report?'],
selfcheck='Why can a detector with a 0.1 % false positive rate still be useless for a fleet?',
examples=[
 ('Routine: the base-rate calculation', d('''<p>One car: 10 messages/s × 86,400 s = 864,000 messages a day. At FPR 0.27 % (k = 3): 864,000 × 0.0027 ≈ 2,333 false alarms per car per day. For 100,000 cars: about 233 million per day. For scale: even a rate as low as 0.055 % (the false-positive rate Cho and Shin report for CIDS, which already aggregates evidence with CUSUM) would give about 475 false alarms per car per day if it applied to every single message. This is why detectors combine evidence before alerting.</p>''')),
 ('Edge case: the log the attacker edits', d('''<p>An attacker who gains control of the head unit deletes the log lines about their entry. With a plain text log, nobody can tell. With a hash chain whose key is held in the TEE (lesson 12), the attacker cannot produce valid MACs for edited entries; the gap shows up when the VSOC verifies the chain, and the first broken link marks where to look.</p>''')),
],
mistakes=d('''Alarming on every single anomaly. Tuning thresholds on a test bench and never on real fleet data. Logging everything, including personal data, forever. Logs that the compromised component can rewrite. Clocks that are not synchronised, so events cannot be ordered. An IDS that blocks traffic on its own and so becomes a way to switch functions off (keep it in monitor mode unless the action is safe).'''),
formal=d('''
<p><b>Threshold detector.</b> Normal intervals ~ N(μ, σ). Alarm if |x − μ| &gt; kσ. FPR = 2(1 − Φ(k)). With injected traffic shifting the interval by s, TPR = 1 − Φ(k − s/σ) + Φ(−k − s/σ). Expected false alarms per day = FPR × messages per day × fleet size. This Gaussian model is a teaching simplification.</p>
<p><b>Sources.</b> Cho and Shin (USENIX Security 2016): CIDS fingerprints ECUs by clock skew, detects shifts with CUSUM, and reports a false-positive rate of 0.055 %. NHTSA (2022) [T.12], [T.13]. UN R155 7.2.2.2 (g), (h) and 7.2.2.4. NIST SP 800-61 Rev. 3: incident response recommendations as a CSF 2.0 community profile.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> On the car, an IDS in monitor mode costs some CPU and storage and nothing the driver notices. The real costs are the VSOC (people, data transfer, storage) and privacy: logs must be minimised and protected. An IDS that blocks traffic can harm features through false positives, so blocking is reserved for messages that are both clearly malicious and safe to drop.</p>'''),
cells=[
 ex('ids-ex', 'Verify a hash-chained log',
    '<p>Each entry is <code>(text, tag)</code>, where <code>tag = HMAC-SHA256(key, previous_tag + text)</code> and the first <code>previous_tag</code> is 32 zero bytes. Write <code>first_bad(key, entries)</code> returning the index of the first entry whose tag does not verify, or <code>None</code> if all are good. Use a constant-time comparison.</p>',
    '''
import hmac, hashlib
def first_bad(key, entries):
    prev = bytes(32)
    ...
''',
    '''
import hmac, hashlib
def first_bad(key, entries):
    prev = bytes(32)
    for i, (text, tag) in enumerate(entries):
        good = hmac.new(key, prev + text.encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(good, tag):
            return i
        prev = tag
    return None
''',
    '''
import hmac, hashlib
KEY = b"demo-key-for-this-lab-only"  # demo key, never use in a product
def mk(texts):
    prev, out = bytes(32), []
    for t in texts:
        tag = hmac.new(KEY, prev + t.encode(), hashlib.sha256).digest(); out.append((t, tag)); prev = tag
    return out
E = mk(["boot ok", "usb media mounted", "adb attempt refused", "user switched"])
expect('first_bad' in globals(), "Define first_bad(key, entries).")
expect(first_bad(KEY, E) is None, "An untouched log should verify completely (return None).")
F = list(E); F[2] = ("nothing happened", F[2][1])
expect(first_bad(KEY, F) == 2, "An edited entry must fail at its own index (2).")
G = E[:1] + E[2:]
expect(first_bad(KEY, G) == 1, "Deleting entry 1 breaks the chain at the next entry (new index 1): each tag covers the previous tag.")
expect(first_bad(b"wrong", E) == 0, "With the wrong key, the very first entry fails.")
expect(uses_call('compare_digest', _src), "Compare tags with hmac.compare_digest, not ==.")
''',
    ['Recompute each tag from <code>prev + text.encode()</code>.', 'Compare with <code>hmac.compare_digest</code>; return the index on mismatch.', 'After a good entry, set <code>prev = tag</code>.'],
    ('ids-vsoc', 'intuition', 'hash chain'),
    ['''
import hmac, hashlib
def first_bad(key, entries):
    for i, (text, tag) in enumerate(entries):
        good = hmac.new(key, text.encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(good, tag):
            return i
    return None
''', '''
import hmac, hashlib
def first_bad(key, entries):
    prev = bytes(32)
    for i, (text, tag) in enumerate(entries):
        if hmac.new(key, prev + text.encode(), hashlib.sha256).digest() != tag:
            return i
        prev = tag
    return None
'''], success='Edits and deletions both break the chain, and you compare tags in constant time.'),
],
questions=[
 mc('ids-q1', 'conceptual', 'Why does an IDS that alarms on every anomalous CAN interval fail at fleet scale?',
    ('A small false-alarm rate times billions of messages is huge', 'The base rate of normal messages dwarfs attacks.'),
    [('Because CAN messages have no timing pattern to learn', 'Most are periodic; that is what the detector uses.', 'If true, timing detection could not work at all.', ('ids-vsoc', 'intuition', 'Most CAN messages are sent periodically')),
     ('Because attacks never change the timing of messages', 'Injected messages disturb the rhythm.', 'If true, the TPR would be zero.', ('ids-vsoc', 'intuition', 'disturbs that rhythm')),
     ('Because false alarms are harmless, so nobody filters them', 'Analysts stop reading alarms that are mostly false.', 'If true, any FPR would be acceptable.', ('ids-vsoc', 'motivation', 'few enough false ones'))]),
 mc('ids-q2', 'conceptual', 'What does raising the threshold k do?',
    ('It lowers both the FPR and the TPR', 'Fewer normal messages and fewer attacks cross the higher bar.'),
    [('It raises both rates', 'A higher bar flags fewer messages.', 'If true, stricter thresholds would alarm more.', ('ids-vsoc', 'intuition', 'Raising k lowers both')),
     ('It lowers false positives without changing detection', 'Some attacks also fall below the higher bar.', 'If true, there would be no trade-off.', ('ids-vsoc', 'intuition', 'ROC curve')),
     ('It changes nothing; only the fleet size matters', 'Fleet size scales the count; k changes the rates.', 'If true, the slider would do nothing.', ('ids-vsoc', 'formal', 'FPR = 2(1 − Φ(k))'))]),
 mc('ids-q3', 'tradeoff', 'Should the on-board IDS block suspicious CAN traffic automatically?',
    ('Usually no: monitor, and block only clear, safe-to-drop attacks', 'False positives in blocking mode would switch off features, which attackers could even trigger.'),
    [('Always yes: blocking is always safer than only monitoring', 'Blocking on false positives harms features and can be triggered deliberately.', 'If true, false positives would cost nothing.', ('ids-vsoc', 'cost', 'blocking is reserved')),
     ('Never: an IDS must not affect traffic, even for clear attacks', 'Narrow, safe blocking is acceptable; the gateway allowlist already blocks.', 'If true, the gateway would also be wrong to block.', ('can-gateway', 'intuition', 'deny by default')),
     ('Yes, and also reboot the head unit whenever an alarm is raised', 'That is denial of service on the driver.', 'If true, availability would not matter.', ('ids-vsoc', 'example', 'becomes a way to switch functions off'))]),
 mc('ids-q4', 'applied', 'An attacker deletes one entry from a hash-chained log whose key lives in the TEE. What does the verifier see?',
    ('The entry after the gap fails to verify', 'Each link depends on the one before it.'),
    [('Nothing; it is invisible', 'Deletion breaks the next link.', 'If true, chains would only detect edits.', ('ids-vsoc', 'intuition', 'deleting or editing an entry breaks every later link')),
     ('Only the deleted entry is flagged by the verifier', 'It is gone; the next one fails.', 'If true, the verifier would know about missing data magically.', ('ids-vsoc', 'example', 'the first broken link marks where to look')),
     ('All entries fail, including those before the gap', 'Entries before the deletion still verify.', 'If true, one deletion would destroy the whole log\'s value.', ('ids-vsoc', 'example', 'the first broken link marks where to look'))]),
 num('ids-n1', 'computational', 'A message arrives 10 times a second. At a false positive rate of 0.27 % per message, about how many false alarms does one car raise per day?',
     2333, 0.003, '10 × 86,400 = 864,000 messages; × 0.0027 ≈ 2,333.',
     [(233, 'Use 864,000 messages a day: 10 per second for 86,400 seconds.', ('ids-vsoc', 'example', 'Routine: the base-rate calculation')),
      (23328, 'The rate is 0.27 %, which is 0.0027, not 0.027.', ('ids-vsoc', 'example', 'Routine: the base-rate calculation'))],
     ('Messages per day × FPR.', ('ids-vsoc', 'example', 'Routine: the base-rate calculation')), unit='alarms'),
 num('ids-n2', 'computational', 'Suppose a detector had a false-positive rate of 0.055 % (the figure Cho and Shin report for their aggregated detector) on each of 864,000 messages a day. About how many false alarms per car per day is that?',
     475, 0.005, '864,000 × 0.00055 = 475.2: still far too many without aggregation.',
     [(4752, '0.055 % is 0.00055.', ('ids-vsoc', 'example', 'false-positive rate Cho and Shin report')),
      (48, '0.055 % is 0.00055, not 0.000055.', ('ids-vsoc', 'example', 'false-positive rate Cho and Shin report'))],
     ('864,000 × 0.00055.', ('ids-vsoc', 'example', 'false-positive rate Cho and Shin report')), unit='alarms'),
],
unlocksText=d('''<p>Lesson 26 steps back from individual controls to the question behind this whole course: how to add protection without making the car worse to use, and what a control should do when it fails.</p>'''),
ahead=None,
))
